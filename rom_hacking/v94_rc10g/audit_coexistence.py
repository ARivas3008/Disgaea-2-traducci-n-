#!/usr/bin/env python3
"""RC10G: audit actual source identities and relocate EBOOT without touching other ISO data.
Developer diagnostic only. Requires locally owned game inputs; no binaries distributed.
"""
import argparse, hashlib, json, pathlib, re, shutil, struct, sys
P=pathlib.Path
ISO="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
RC08="203b3904094ccbf0a17aa540bce680c38bcbbcb43718d22e3042329c367d4f54"
RC10F="e39ccdf9ace2994f58dc01461f7d40a7aed03bed92a001a7dfe0bae25af99eb4"
SECTOR=2048
TARGETS=[
("CM110",2002141,"talk01_jp.dat",369,0x15dd4,"54ee5ed642c4a9b76930827b0d84dd8dba25b65ce23b890da37652284bc03b07",[(28,90,3),(97,115,3),(122,138,9)],13),
("CM210",2002142,"talk01_jp.dat",371,0x15ec7,"fd65cbc0bc05eb0d05c7a598d86f63b414593224a37884556fabe34360acd185",[(28,92,3),(99,165,3),(172,236,9)],13),
("EXTRA",3014011,"talk00.dat",1289,0x2851a,"56cadcb11ece419ddb2e50dd901e5de3a874967b240ca0ee36377875205ba460",[(28,66,9)],1),
("CM121",2002041,"talk01_jp.dat",141,0xe455,"03e9b8d98c627148eeb58c67c258a80665299e21aa500997cbf3e04fe7d07907",[(28,549,9),(552,588,3)],13)]
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(p,o,n):
    with p.open("rb") as f:f.seek(o);b=f.read(n)
    need(len(b)==n,"truncated input");return b
def both(b):
    need(len(b)==8,"dual endian size")
    a,c=struct.unpack("<I",b[:4])[0],struct.unpack(">I",b[4:])[0]
    need(a==c,"dual endian mismatch");return a
def encboth(n):return struct.pack("<I",n)+struct.pack(">I",n)
def directory(p):
    """Walk the primary ISO9660 tree; reject duplicate, multi-extent and interleaved entries."""
    size=p.stat().st_size
    need(size%SECTOR==0,"ISO sector alignment")
    vd=read(p,16*SECTOR,SECTOR)
    need(vd[:7]==b"\x01CD001\x01" and both(vd[80:88])*SECTOR==size,"primary volume")
    need(read(p,17*SECTOR,7)==b"\xffCD001\x01","unexpected descriptor layout")
    def parse(b):
        need(len(b)>=34 and b[0]==len(b) and b[32]<=len(b)-33,"directory entry")
        l,z=both(b[2:10]),both(b[10:18])
        need(b[1]==b[26]==b[27]==0 and not b[25]&128 and l*SECTOR+z<=size,"unsupported extent")
        return b[33:33+b[32]],l,z,b[25]
    rows={};visited=set()
    def walk(l,z,prefix):
        need((l,z) not in visited,"directory cycle");visited.add((l,z))
        b=read(p,l*SECTOR,z);i=0
        while i<z:
            k=b[i]
            if not k:i=(i//SECTOR+1)*SECTOR;continue
            need(i+k<=z and i//SECTOR==(i+k-1)//SECTOR,"directory record bounds")
            name,loc,n,flag=parse(b[i:i+k]);pos=l*SECTOR+i;i+=k
            if name in (b"\0",b"\1"):continue
            name=prefix+"/"+name.decode("ascii").split(";")[0]
            need(name not in rows,"duplicate path")
            rows[name]=(loc,n,pos,flag)
            if flag&2:walk(loc,n,name)
    _,l,z,_=parse(vd[156:156+vd[156]]);walk(l,z,"")
    return rows
def unpack_talks(p):
    rows=directory(p)
    def member(suffix):
        a=[v for k,v in rows.items() if k.upper().endswith("/"+suffix)]
        need(len(a)==1,"unique ISO resource "+suffix)
        l,z,_,_=a[0];return read(p,l*SECTOR,z)
    # Native LZS and archive format, with explicit checks independent of assert.
    def decode(s):
        need(len(s)>=16 and s[:4]==b"dat\0" and struct.unpack_from("<I",s,8)[0]==len(s)-4,"LZS header")
        size=struct.unpack_from("<I",s,4)[0];m=s[12];out=bytearray();i=16
        need(0<size<=32<<20,"LZS size bound")
        while i<len(s):
            b=s[i];i+=1
            if b!=m:out.append(b)
            else:
                need(i<len(s),"LZS marker");d=s[i];i+=1
                if d==m:out.append(m)
                else:
                    need(i<len(s),"LZS length");n=s[i];i+=1;d-=d>m
                    need(0<d<=len(out) and n>0,"LZS backreference")
                    out.extend((out[-d:]*((n+d-1)//d))[:n])
            need(len(out)<=size,"LZS overflow")
        need(len(out)==size,"LZS size");return bytes(out)
    def assets(b):
        need(len(b)>=16,"START header")
        n=struct.unpack_from("<I",b)[0];base=16+32*n;pos=base;out={}
        need(base<=len(b),"START table")
        for i in range(n):
            e,name=struct.unpack_from("<I28s",b,16+32*i);e+=base
            name=name.split(b"\0")[0].decode("ascii")
            need(pos<=e<=len(b) and name not in out,"START member")
            out[name]=b[pos:e];pos=e
        need(pos==len(b),"START extent");return out
    pack=member("SCRIPTPACK.DAT");start=member("START_JP.LZS")
    a=assets(decode(start));talks={"talk00.dat":a["talk00.dat"]}
    need(pack[:8]==b"NISPACK\0","NISPACK")
    count=struct.unpack_from("<I",pack,12)[0]
    need(16+44*count<=len(pack),"NISPACK header")
    for i in range(count):
        h=16+44*i;n,o,z,_=struct.unpack_from("<32sIII",pack,h)
        n=n.split(b"\0")[0].decode("ascii")
        need(16+44*count<=o<=o+z<=len(pack),"NISPACK member bounds")
        if n.startswith("talk"):
            need(n not in talks,"duplicate TALK");talks[n]=pack[o:o+z]
    return talks,sha(pack),sha(start)
def records(t):
    n,m=struct.unpack_from("<II",t);base=8+32*n
    need(n==m and base<=len(t),"TALK header")
    off=[base+struct.unpack_from("<I",t,8+32*i)[0] for i in range(n)]+[len(t)]
    need(all(base<=a<=b<=len(t) for a,b in zip(off,off[1:])),"TALK bounds")
    return [(struct.unpack_from("<I",t,12+32*i)[0],a,t[a:b]) for i,(a,b) in enumerate(zip(off,off[1:]))]
def occurrences(t,b):
    i=0;out=[]
    while True:
        i=t.find(b,i)
        if i<0:return out
        out.append(i);i+=1
def audit_talks(original,candidate=None):
    r={n:records(t) for n,t in original.items()}
    c={n:records(t) for n,t in candidate.items()} if candidate is not None else None
    if c is not None:
        need(set(c)==set(r) and all([x[0] for x in c[n]]==[x[0] for x in r[n]] for n in r),"record topology changed")
    # The original ritual was already integrated by RC08. Its original full
    # identity must not accidentally trigger the new diagnostic overlay.
    ev,off,ritual=r["talk01_jp.dat"][920]
    need((ev,off,sha(ritual))==(101,0x29ceb,"9e4557f3ce1a57b0d696047b7eaddf44b06c479016471430830fe2bc0e5653b7"),"ritual identity")
    need({(n,o) for n,t in original.items() for o in occurrences(t,ritual)}=={("talk01_jp.dat",off)},"ritual source collision")
    if c is not None:
        need(not any(occurrences(t,ritual) for t in candidate.values()),"legacy ritual still matches new overlay")
    report=[]
    for sec,ev,name,idx,off,digest,spans,nocc in TARGETS:
        e,o,b=r[name][idx]
        need((e,o,sha(b))==(ev,off,digest),"source identity")
        last=0
        for s,z,t in spans:
            need(last<=s<z<len(b) and b[z]==t,"terminal or overlap")
            # Never consume opaque instructions, even if endpoints look plausible.
            need(re.fullmatch(rb"\x01[^\x00\x01-\x1f]+\x00(?:(?:\x02)?\x01[^\x00\x01-\x1f]+\x00)*",b[s:z]) is not None,"non-row bytes inside span")
            last=z
        hits={(n,i) for n,rs in r.items() for i,(v,o,x) in enumerate(rs) if x==b}
        need(len(hits)==nocc and all(i==idx and r[n][i][0]==ev for n,i in hits),"source aliases")
        expected={(n,r[n][i][1]) for n,i in hits}
        found={(n,o) for n,t in original.items() for o in occurrences(t,b)}
        need(found==expected,"source substring collision")
        if c is not None:
            need(all(c[n][i][2]==b for n,i in hits),"pending record changed by legacy candidate")
            expected={(n,c[n][i][1]) for n,i in hits}
            found={(n,o) for n,t in candidate.items() for o in occurrences(t,b)}
            need(found==expected,"candidate substring collision")
        report.append(dict(section=sec,event=ev,record=idx,bytes=len(b),sha256=digest,spans=len(spans),occurrences=len(hits),opaque_span_bytes=0,candidate_verified=c is not None))
    return dict(members=len(r),physical_records=sum(map(len,r.values())),targets=report,physical_target_copies=sum(x["occurrences"] for x in report),legacy_ritual_exclusion_verified=c is not None)
def relocate(base,out,elf):
    """Append EBOOT to the physical end. Only three ISO metadata fields may change."""
    need(not out.exists() and bool(elf),"output exists or empty ELF")
    before=directory(base);key="/PSP_GAME/SYSDIR/EBOOT.BIN"
    need(key in before,"EBOOT path")
    l,z,entry,flag=before[key]
    need(entry==49304 and not flag&2,"unexpected EBOOT directory")
    size=base.stat().st_size;new_l=size//SECTOR;volume=(size+len(elf)+SECTOR-1)//SECTOR
    patches=[(16*SECTOR+80,encboth(volume)),(entry+2,encboth(new_l)),(entry+10,encboth(len(elf)))]
    created=False
    try:
        with out.open("xb") as f:
            created=True
            with base.open("rb") as g:shutil.copyfileobj(g,f,4<<20)
            f.write(elf);f.write(bytes(volume*SECTOR-size-len(elf)))
            for o,b in patches:f.seek(o);f.write(b)
        after=directory(out);expect=dict(before);expect[key]=(new_l,len(elf),entry,flag)
        need(after==expect and read(out,new_l*SECTOR,len(elf))==elf,"relocation readback")
        need(read(out,l*SECTOR,z)==read(base,l*SECTOR,z),"legacy EBOOT extent changed")
        # Independently prove the entire old prefix is reversible, not only selected members.
        h=hashlib.sha256()
        with out.open("rb") as f,base.open("rb") as g:
            pos=0
            for o,b in sorted(patches):
                while pos<o:
                    block=f.read(min(4<<20,o-pos));need(bool(block),"prefix truncated");h.update(block);pos+=len(block)
                need(f.read(len(b))==b,"metadata readback");g.seek(o);h.update(g.read(len(b)));pos+=len(b)
            while pos<size:
                block=f.read(min(4<<20,size-pos));need(bool(block),"prefix truncated");h.update(block);pos+=len(block)
        need(h.hexdigest()==fsha(base),"unexpected ISO change")
        return dict(iso_sha256=fsha(out),eboot_sha256=sha(elf),old_lba=l,new_lba=new_l,old_bytes=z,new_bytes=len(elf),directory_entries=len(before),prefix_reverse_verified=True,release_allowed=False)
    except BaseException:
        if created:out.unlink(missing_ok=True)
        raise
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("original",type=P)
    p.add_argument("--base",type=P);p.add_argument("--probe",type=P);p.add_argument("--output",type=P)
    p.add_argument("--diagnostic",action="store_true",required=True);a=p.parse_args()
    need(fsha(a.original)==ISO,"original ISO pin")
    orig,ph,sh=unpack_talks(a.original)
    need(ph=="9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812" and sh=="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18","source resource pins")
    q=audit_talks(orig)
    if any((a.base,a.probe,a.output)):
        need(all((a.base,a.probe,a.output)),"all merge arguments required")
        need(fsha(a.base)==RC08 and fsha(a.probe)==RC10F,"candidate pins")
        cand,ph,sh=unpack_talks(a.base)
        need(ph=="76eeb69f2f6d5f224cafabec35ed6b065c514fb169d1596412b29f9623ad30fe" and sh=="2f4d7960d779c0a3fe351e154494849b7df6e8da2cb09dd23234c6e5bbda44cf","legacy resources")
        q=audit_talks(orig,cand)
        sys.path.insert(0,str(P(__file__).resolve().parent.parent/"v94_rc10f"))
        import merge_rc08 as m
        elf=m.merge(m.eboot(a.base)[1],m.eboot(a.probe)[1])
        q["relocation"]=relocate(a.base,a.output,elf)
    print(json.dumps(q,indent=2))
if __name__=="__main__":main()
