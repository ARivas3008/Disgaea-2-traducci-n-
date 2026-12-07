#!/usr/bin/env python3
"""RC11A: add two reviewed opaque-boundary records to the exact RC10I diagnostic.
Only native dialogue rows are replaced; all intervening instructions remain original.
"""
import argparse, hashlib, json, pathlib, re, struct, sys
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path[:0]=[str(RH/x) for x in ('v94_rc10g','v94_rc10f','v94_rc05','v93_s01','start_jp')]
import audit_coexistence as ac
import indexed_overlay as io
import build_indexed_probe as bi
import merge_rc08 as m
import persistent_layout as pl
from apply_system import decode,assets
import start_jp_tool as st
MASTER="95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45"
RC10I="9e64f21dbe4cf6d40ecbb2ec1a5cea4d0468016a31afd6b971626f164cf8dd25"
OLD_BANK="9f90e419a501fb7f0e5bd5f2175afad76f20f8c87824b0bfb3eb36053bc57fd6"
TARGETS=[
(("CM521","503","talk05_jp.dat","924","0x2A696"),"53b83a1401e5f30adf68b109ed7e945f65fab799a04ed0f9d4da17855b93ae43",[(23,87,3),(104,196,3),(213,263,3),(280,344,3),(361,475,3),(492,550,3),(567,659,2),(670,786,2),(797,863,3)]),
(("EXTRA","1216","talk12_jp.dat","950","0x2DB80"),"e917f3f7481ab8f7c964b95182271162939b959c3dc20549d9480d93bc0295d8",[(85,105,3),(130,150,3)])]
def need(v,msg):
    if not v:raise ValueError(msg)
def gitblob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def prepare(original,aligned,start,dlc):
    orig,_,_=ac.unpack_talks(original);cur,_,_=ac.unpack_talks(aligned)
    ac.audit_talks(orig,cur)
    raw=(RH.parent/"script/master/GAME_SCRIPT_MASTER.json").read_bytes()
    need(gitblob(raw)==MASTER,"master pin")
    lookup={(s["id"],*e[:4]):e for s in json.loads(raw)["narrative"]["sections"] for e in s["entries"]}
    start=start.read_bytes()
    records,prior=bi.cross_payloads(original,start,io.record(original))
    a=assets(decode(start));adv,enc=pl.font_codec(a["fontB.fnt"],a["fontB.ftd"])
    r={n:ac.records(t) for n,t in orig.items()};c={n:ac.records(t) for n,t in cur.items()}
    ds=[]
    for i in range(18):
        b=(dlc/f"DL_JP_{i:02d}.EDAT").read_bytes()
        ds.append(st.assets(st.decode(st.get(b)))["talk00.dat"])
    report=[]
    for key,h,spans in TARGETS:
        sec,ev,n,i,o=key;i=int(i);e=lookup[key];v,off,b=r[n][i]
        need((v,off,io.sha(b))==(int(ev),int(o,16),h),"record pin")
        need(c[n][i][2]==b,"prior record changed")
        for source in (orig,cur):
            rs={n:ac.records(t) for n,t in source.items()}
            expected={(n,rs[n][i][1])}
            need({(n,j) for n,t in source.items() for j in ac.occurrences(t,b)}==expected,"unexpected alias")
        need(not any(ac.occurrences(t,b) for t in ds),"unexpected DLC alias")
        jp=[l for l in e[6].splitlines() if l.strip() and not l.endswith("：")]
        native=[m[1].decode("cp932") for m in re.finditer(rb"\x01([^\x00\x01-\x1f]+)\x00",b)]
        need(jp==native,"Japanese row inventory")
        if sec=="CM521":
            lines=[l.split(": ",1)[1] if ": " in l else l for l in e[7].strip().splitlines() if l.strip()]
            need(len(lines)==9 and all(x.startswith("(") and x.endswith(")") for x in lines[6:]),"Rozalin internal monologue")
        else:
            ls=e[7].strip().splitlines()
            need(ls[0].startswith("Interlocutor no identificado") and len(ls)==3 and ls[1]==ls[2]=="."*32,"silent lines")
            lines=ls[1:]
        need(len(lines)==len(spans),"Spanish span inventory")
        built=[];rows=[];pos=0;new=bytearray();reversed_record=bytearray()
        for (s,z,t),text in zip(spans,lines):
            need(pos<=s<z<len(b) and b[z]==t,"span/terminal")
            need(re.fullmatch(rb"\x01[^\x00\x01-\x1f]+\x00(?:(?:\x02)?\x01[^\x00\x01-\x1f]+\x00)*",b[s:z]) is not None,"opaque span")
            pages=pl.paginate(text,340,101,adv,enc)
            need(" ".join(l for pg in pages for l in pg)==text,"editorial loss")
            ov=b"\x02".join(b"".join(b"\x01"+enc(l)+b"\0" for l in pg) for pg in pages)
            new.extend(b[pos:s]);new.extend(ov)
            reversed_record.extend(b[pos:s]);reversed_record.extend(b[s:z]);pos=z
            built.append((s,z,t,ov))
            rows.append(dict(span=[s,z],terminal=t,pages=len(pages),rows=sum(map(len,pages)),max_width=max(sum(map(adv,l)) for pg in pages for l in pg),sha256=io.sha(ov)))
        new.extend(b[pos:]);reversed_record.extend(b[pos:])
        need(bytes(reversed_record)==b,"reverse")
        pos=outpos=0
        for s,z,t,ov in built:
            gap=b[pos:s]
            need(new[outpos:outpos+len(gap)]==gap,"opaque instructions")
            outpos+=len(gap)+len(ov);pos=z
        need(new[outpos:]==b[pos:],"native terminal")
        records.append((b,built));report.append(dict(key=list(key),record_sha256=h,groups=rows,physical_copies=1))
    return records,report
def merge(old,redirect,prior):
    need(io.sha(old)==m.RC08_ELF and io.sha(old[0x1c0000:])==m.RC08_BANK,"legacy bank")
    op,oh=m.headers(old,2);np,nh=m.headers(redirect,2);h=nh[1]
    need(h[2]==io.CAVE and all(x[2]+x[5]<=h[2] or h[2]+h[5]<=x[2] for x in oh),"resident collision")
    bank=redirect[io.BANK:];oldbank=prior[io.BANK:]
    need(io.sha(oldbank)==OLD_BANK and bank.startswith(oldbank),"prior overlay bank prefix")
    site=io.SITE-io.BASE+0x54
    need(old[site:site+8]==bytes.fromhex("b0d2658c0100033c") and redirect[site:site+8]==prior[site:site+8],"dispatch")
    off=(max(op+64,max(x[1]+x[4] for x in oh))+15)&~15;ph=(off+h[4]+15)&~15
    need(ph+96<=0x1c0000 and not any(old[off:ph+96]),"ELF gap")
    a=bytearray(old);a[site:site+8]=redirect[site:site+8]
    a[off:off+h[4]]=redirect[h[1]:h[1]+h[4]]
    a[ph:ph+64]=old[op:op+64];a[ph+64:ph+96]=struct.pack("<8I",h[0],off,*h[2:])
    struct.pack_into("<I",a,28,ph);struct.pack_into("<H",a,44,3)
    restored=bytearray(a)
    for lo,hi in [(28,32),(44,46),(site,site+8),(off,ph+96)]:restored[lo:hi]=old[lo:hi]
    need(restored==old and a[0x1c0000:]==old[0x1c0000:],"legacy preservation")
    a.extend(bytes(io.BANK-len(a)));a.extend(bank)
    return bytes(a)
def build(original,elf,aligned,start,prior,dlc,out):
    for p,h in [(original,io.ISO),(elf,io.ELF),(aligned,m.RC08),(start,bi.rc05.START),(prior,RC10I)]:need(io.fsha(p)==h,"input pin "+str(p))
    records,report=prepare(original,aligned,start,dlc)
    redirect,q=io.build_elf(elf.read_bytes(),records)
    a=merge(m.eboot(aligned)[1],redirect,m.eboot(prior)[1])
    result=ac.relocate(aligned,out,a)
    # Every previous ISO resource stays identical, including the original legacy rows.
    t0,ph0,sh0=ac.unpack_talks(prior);t1,ph1,sh1=ac.unpack_talks(out)
    need(t0==t1 and ph0==ph1 and sh0==sh1,"prior narrative resources")
    return dict(**result,index=q,new_blocks=report,prior_static=1039,new_static=2,total_static=1041,pending=663,runtime_certified=False)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("original","elf","aligned","start","prior","dlc","output"):p.add_argument(n,type=P)
    p.add_argument("--diagnostic",action="store_true",required=True)
    a=p.parse_args();print(json.dumps(build(a.original,a.elf,a.aligned,a.start,a.prior,a.dlc,a.output),indent=2))
