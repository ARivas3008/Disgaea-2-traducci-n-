#!/usr/bin/env python3
"""RC10F: merge the indexed diagnostic with the exact aligned RC08 candidate.
Developer-only; not a runtime certification. No commercial data is shipped.
"""
import argparse, hashlib, pathlib, shutil, struct
P=pathlib.Path
RC08="203b3904094ccbf0a17aa540bce680c38bcbbcb43718d22e3042329c367d4f54"
RC08_ELF="c2c3edfd39db80dc0b86dbb21cab91e5758b7b65c559c68834d45fde65ae15ec"
RC08_BANK="3a3a231073400004ea5faff37f0bdd0e82d189714835561d37a994b67f558889"
RC10F="e39ccdf9ace2994f58dc01461f7d40a7aed03bed92a001a7dfe0bae25af99eb4"
RC10F_ELF="0fe3075773b88aa462934ef9ea817a105366da5ec5d14c769137139fa7aa535e"
BASE=0x08804000;SITE=0x08891574;BANK_OLD=0x1c0000;BANK_NEW=0x240000
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def eboot(p):
    with p.open("rb") as f:
        f.seek(49306);l,l2=struct.unpack("<I",f.read(4))[0],struct.unpack(">I",f.read(4))[0]
        z,z2=struct.unpack("<I",f.read(4))[0],struct.unpack(">I",f.read(4))[0]
        need(l==l2 and z==z2 and l*2048+z<=p.stat().st_size,"ISO extent")
        f.seek(l*2048);return l,f.read(z)
def headers(b,n):
    off=struct.unpack_from("<I",b,28)[0]
    need(struct.unpack_from("<HH",b,42)==(32,n) and off+32*n<=len(b),"ELF headers")
    h=[struct.unpack_from("<8I",b,off+32*i) for i in range(n)]
    need(all(x[0]==1 and x[1]+x[4]<=len(b) and x[4]<=x[5] for x in h),"segment bounds")
    return off,h
def merge(old,new):
    need(sha(old)==RC08_ELF and sha(new)==RC10F_ELF,"ELF hash")
    need(len(old)==BANK_OLD+3776*128 and sha(old[BANK_OLD:])==RC08_BANK,"legacy row bank")
    op,oh=headers(old,2);np,nh=headers(new,3)
    h=nh[2];need(h[2]==0x08d41000 and h[4]==8355,"new segment")
    need(all(x[2]+x[5]<=h[2] or h[2]+h[5]<=x[2] for x in oh),"RAM collision")
    need(len(old)<=BANK_NEW and sha(new[BANK_NEW:])=="9f90e419a501fb7f0e5bd5f2175afad76f20f8c87824b0bfb3eb36053bc57fd6","disk bank")
    site=SITE-BASE+0x54
    need(old[site:site+8]==bytes.fromhex("b0d2658c0100033c"),"dispatch collision")
    need(new[site:site+8]==struct.pack("<II",0x08000000|((h[2]>>2)&0x3ffffff),0),"dispatch target")
    # Retain existing resident segment, legacy parser, legacy row bank and old headers.
    off=(max(op+64,max(x[1]+x[4] for x in oh))+15)&~15
    ph=(off+h[4]+15)&~15
    need(ph+96<=BANK_OLD and not any(old[off:ph+96]),"nonempty ELF gap")
    a=bytearray(old);a[site:site+8]=new[site:site+8]
    a[off:off+h[4]]=new[h[1]:h[1]+h[4]]
    a[ph:ph+64]=old[op:op+64]
    a[ph+64:ph+96]=struct.pack("<8I",h[0],off,*h[2:])
    struct.pack_into("<I",a,28,ph);struct.pack_into("<H",a,44,3)
    a.extend(bytes(BANK_NEW-len(a)));a.extend(new[BANK_NEW:])
    need(a[BANK_OLD:BANK_OLD+3776*128]==old[BANK_OLD:],"old bank changed")
    restored=bytearray(a[:len(old)])
    for lo,hi in [(28,32),(44,46),(site,site+8),(off,ph+96)]:restored[lo:hi]=old[lo:hi]
    need(restored==old,"unexpected legacy modification")
    return bytes(a)
def build(base,probe,out):
    need(fsha(base)==RC08 and fsha(probe)==RC10F and not out.exists(),"input pins or existing output")
    l,old=eboot(base);_,new=eboot(probe);a=merge(old,new)
    # Require the legacy EBOOT to be at the tail; never overwrite a following ISO member.
    pos=l*2048;need(base.stat().st_size-pos-len(old)<32768 and base.stat().st_size>=pos+len(old),"legacy tail")
    with base.open("rb") as f:
        f.seek(pos+len(old));need(not any(f.read()),"legacy tail padding")
    volume=(pos+len(a)+2047)//2048
    try:
        shutil.copyfile(base,out)
        with out.open("r+b") as f:
            f.seek(pos);f.write(a);f.write(bytes(volume*2048-pos-len(a)));f.truncate(volume*2048)
            for off,v in [(49314,len(a)),(16*2048+80,volume)]:
                f.seek(off);f.write(struct.pack("<I",v)+struct.pack(">I",v))
        need(eboot(out)==(l,a),"EBOOT readback")
    except BaseException:
        out.unlink(missing_ok=True);raise
    return {"iso_sha256":fsha(out),"elf_sha256":sha(a),"legacy_bank_preserved":True,"runtime_certified":False,"release_allowed":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("base","probe","output"):p.add_argument(n,type=P)
    p.add_argument("--diagnostic",action="store_true",required=True)
    a=p.parse_args();print(build(a.base,a.probe,a.output))
