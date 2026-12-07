#!/usr/bin/env python3
"""RC10F: reproduce indexed five-record diagnostic, isolated diagnostic."""
import argparse,hashlib,json,pathlib,shutil,struct,sys
import indexed_overlay as probe
import re
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path[:0]=[str(RH/'v94_rc05'),str(RH/'v93_s01')]
import build_native_stride112 as rc05
import persistent_layout as layout
from apply_system import decode,assets
def need(v,m):
    if not v:raise ValueError(m)
def gitblob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def payloads(start,body):
    need(probe.sha(start)==rc05.START,"RC04 START")
    raw=decode(start)
    need(probe.sha(raw)=="2a28bec4aa43af44355e6f1a29c713dd85f3009893e2cae3d0f50778b22b3657","decoded START")
    a=assets(raw);advance,encode=layout.font_codec(a["fontB.fnt"],a["fontB.ftd"])
    plan=(RH/'v92_p05_event101/EVENT101_PLAN.json').read_bytes()
    need(gitblob(plan)=="7f701d7b97b9bde0630e3bd44d7778bb98e424f1","plan")
    p=json.loads(plan)
    correction=json.loads((RH/'v94_rc06/EDITORIAL_OVERRIDE.json').read_text())
    c=correction["changes"][0]
    need(p["master_blob"]==correction["base_master_blob"]=="95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45","master")
    need(correction["event_plan_blob"]==gitblob(plan) and c["record"]==920 and c["event"]==101 and c["group_offset"]==85 and c["old_es"]==p["groups"][0]["es"] and c["new_es"]=="Oye, ¿de verdad vas a hacerlo?","override")
    entries=[];reports=[]
    for i,(s,e,t) in enumerate([(85,117,2),(140,212,3),(248,330,2)]):
        g=p["groups"][i];need(g["offset"]==s and g["terminal"]==t,"group")
        native=b"".join(b"\x01"+line.encode("cp932")+b"\0" for line in g["jp"])
        need(body[s:e]==native and body[e]==t,"original rows")
        txt=c["new_es"] if i==0 else g["es"]
        pages=layout.paginate(txt,340,101,advance,encode)
        ov=b"\x02".join(b"".join(b"\x01"+encode(row)+b"\0" for row in page) for page in pages)
        entries.append((s,e,t,ov))
        reports.append(dict(span=[s,e],terminal=t,pages=pages,widths=[[sum(map(advance,row)) for row in page] for page in pages],row_bytes=[[len(encode(row))+1 for row in page] for page in pages],sha256=probe.sha(ov)))
    return entries,reports
TARGETS=[
("CM110","2002141","talk01_jp.dat","369","0x15DD4","54ee5ed642c4a9b76930827b0d84dd8dba25b65ce23b890da37652284bc03b07",[(28,90,3),(97,115,3),(122,138,9)],13),
("CM210","2002142","talk01_jp.dat","371","0x15EC7","fd65cbc0bc05eb0d05c7a598d86f63b414593224a37884556fabe34360acd185",[(28,92,3),(99,165,3),(172,236,9)],13),
("EXTRA","3014011","talk00.dat","1289","0x2851A","56cadcb11ece419ddb2e50dd901e5de3a874967b240ca0ee36377875205ba460",[(28,66,9)],1),
("CM121","2002041","talk01_jp.dat","141","0xE455","03e9b8d98c627148eeb58c67c258a80665299e21aa500997cbf3e04fe7d07907",[(28,549,9),(552,588,3)],13)]
def talk_records(t):
    n,m=struct.unpack_from("<II",t);base=8+32*n
    need(n==m and base<=len(t),"TALK header")
    offs=[base+struct.unpack_from("<I",t,8+32*i)[0] for i in range(n)]+[len(t)]
    need(all(base<=a<=b<=len(t) for a,b in zip(offs,offs[1:])),"TALK bounds")
    return [(struct.unpack_from("<I",t,12+32*i)[0],a,t[a:b]) for i,(a,b) in enumerate(zip(offs,offs[1:]))]
def cross_payloads(iso,start,ritual):
    with iso.open("rb") as f:
        f.seek(508264448);pack=f.read(3362798)
        f.seek(511639552);original_start=f.read(5012594)
    need(probe.sha(pack)=="9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812","pack")
    need(probe.sha(original_start)=="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18","original START")
    talks={"talk00.dat":assets(decode(original_start))["talk00.dat"]}
    for h in range(16,16+44*struct.unpack_from("<I",pack,12)[0],44):
        n=pack[h:h+32].split(b"\0")[0].decode();o,z=struct.unpack_from("<II",pack,h+32)
        if n.startswith("talk"):talks[n]=pack[o:o+z]
    tr={n:talk_records(t) for n,t in talks.items()}
    raw=(RH.parent/"script/master/GAME_SCRIPT_MASTER.json").read_bytes()
    need(gitblob(raw)=="95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45","master pin")
    master={(s["id"],*e[:4]):e for s in json.loads(raw)["narrative"]["sections"] for e in s["entries"]}
    a=assets(decode(start));adv,enc=layout.font_codec(a["fontB.fnt"],a["fontB.ftd"])
    entries,rep=payloads(start,ritual);records=[(ritual,entries)];report=[{"event":101,"groups":rep}]
    for sec,ev,name,idx,off,h,spans,nocc in TARGETS:
        e=master[(sec,ev,name,idx,off)];ev0,off0,body=tr[name][int(idx)]
        need((ev0,off0,probe.sha(body))==(int(ev),int(off,16),h),"original record")
        hits=[(n,i,v) for n,t in tr.items() for i,(v,o,b) in enumerate(t) if b==body]
        need(len(hits)==nocc==sum(t.count(body) for t in talks.values()) and all(i==int(idx) and v==int(ev) for n,i,v in hits),"record aliases")
        jp=[l for l in e[6].splitlines() if l.strip() and not l.endswith("：")]
        native=[m[1].decode("cp932") for m in re.finditer(rb"\x01([^\x00\x01-\x1f]+)\x00",body)]
        need(jp==native,"Japanese master rows")
        texts=[]
        for line in e[7].strip().splitlines():
            if not line.strip():continue
            if ": " in line and (not texts or line.split(": ",1)[0] in ("Taro","Adell","Rozalin") or line.startswith("Interlocutor no identificado")):
                texts.append(line.split(": ",1)[1])
            else:
                need(bool(texts),"speaker");texts[-1]+=" "+line
        need(len(texts)==len(spans),"master turns")
        es=[];rows=[]
        for (s,z,t),txt in zip(spans,texts):
            pg=layout.paginate(txt,340,101,adv,enc)
            ov=b"\x02".join(b"".join(b"\x01"+enc(l)+b"\0" for l in p) for p in pg)
            es.append((s,z,t,ov));rows.append({"span":[s,z],"terminal":t,"pages":len(pg),"rows":sum(map(len,pg)),"max_width":max(sum(map(adv,l)) for p in pg for l in p),"sha256":probe.sha(ov)})
        records.append((body,es));report.append({"key":[sec,ev,name,idx,off],"occurrences":nocc,"groups":rows})
    return records,report
def merge(original,render,redirect):
    pph=struct.unpack_from("<I",redirect,28)[0];rph=struct.unpack_from("<I",render,28)[0]
    typ,fo,va,pa,fs,ms,fl,al=struct.unpack_from("<8I",redirect,pph+32)
    need(va==probe.CAVE and fo+fs<=pph,"overlay bounds")
    for i in range(2):
        _,_,v,_,_,m,_,_=struct.unpack_from("<8I",render,rph+32*i)
        need(v+m<=va or va+ms<=v,"segment overlap")
    a=bytearray(render);site=probe.SITE-probe.BASE+0x54
    need(a[site:site+8]==original[site:site+8],"hook collision")
    a[site:site+8]=redirect[site:site+8]
    no=(len(a)+15)&~15;a.extend(bytes(no-len(a)));a.extend(redirect[fo:fo+fs])
    ph=(len(a)+15)&~15;a.extend(bytes(ph-len(a)));a.extend(render[rph:rph+64])
    a.extend(struct.pack("<8I",typ,no,va,pa,fs,ms,fl,al))
    struct.pack_into("<I",a,28,ph);struct.pack_into("<H",a,44,3)
    need(len(a)<=probe.BANK,"bank collision");a.extend(bytes(probe.BANK-len(a)));a.extend(redirect[probe.BANK:])
    need(probe.sha(a)=="0fe3075773b88aa462934ef9ea817a105366da5ec5d14c769137139fa7aa535e","merged ELF")
    return bytes(a)
def build(iso,elf,start,out):
    need(probe.fsha(iso)==probe.ISO and not out.exists(),"source or output")
    b=elf.read_bytes();s=start.read_bytes();body=probe.record(iso)
    records,reports=cross_payloads(iso,s,body)
    redirect,q=probe.build_elf(b,records)
    merged=merge(b,rc05.stride112(rc05.native(b)),redirect)
    pos=iso.stat().st_size;need(pos%2048==0,"ISO alignment");volume=(pos+len(merged)+2047)//2048
    try:
        shutil.copyfile(iso,out)
        with out.open("r+b") as f:
            f.seek(pos);f.write(merged);f.write(bytes(volume*2048-pos-len(merged)))
            for off,v in [(49306,pos//2048),(49314,len(merged)),(16*2048+80,volume),(52920,len(s))]:
                f.seek(off);f.write(struct.pack("<I",v)+struct.pack(">I",v))
            f.seek(511639552);f.write(s);f.write(bytes(5012594-len(s)))
            f.seek(508264448);need(probe.sha(f.read(3362798))=="9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812","SCRIPTPACK readback")
        h=probe.fsha(out);need(h=="e39ccdf9ace2994f58dc01461f7d40a7aed03bed92a001a7dfe0bae25af99eb4","ISO output")
    except BaseException:
        out.unlink(missing_ok=True);raise
    return {**q,"groups":reports,"iso_sha256":h,"merged_elf_sha256":probe.sha(merged),"release_allowed":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("iso","elf","start","output"):p.add_argument(n,type=P)
    p.add_argument("--diagnostic",action="store_true",required=True)
    a=p.parse_args();print(json.dumps(build(a.iso,a.elf,a.start,a.output),ensure_ascii=False,indent=2))
