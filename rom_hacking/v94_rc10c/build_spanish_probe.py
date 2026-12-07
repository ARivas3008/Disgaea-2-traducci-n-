#!/usr/bin/env python3
"""RC10C: first Spanish disk-backed intervention, isolated developer candidate."""
import argparse, hashlib, json, pathlib, shutil, struct, sys
import overlay_elf as probe
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path[:0]=[str(RH/'v94_rc05'),str(RH/'v93_s01')]
import build_native_stride112 as rc05
import persistent_layout as layout
from apply_system import decode, assets
START=rc05.START
EXPECTED="fc7fa15189afa0c933c846a9ddf4f5c1b65b6c00fbd4cf7a34cdc44774a9ec91"
MASTER="95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45"
PLAN="7f701d7b97b9bde0630e3bd44d7778bb98e424f1"
def need(v,m):
    if not v:raise ValueError(m)
def gitblob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def payload(start):
    need(probe.sha(start)==START,"RC04 compressed START")
    raw=decode(start)
    need(probe.sha(raw)=="2a28bec4aa43af44355e6f1a29c713dd85f3009893e2cae3d0f50778b22b3657","RC04 decompressed START")
    a=assets(raw)
    plan=(RH/'v92_p05_event101/EVENT101_PLAN.json').read_bytes()
    need(gitblob(plan)==PLAN,"event plan")
    p=json.loads(plan);g=p["groups"][0]
    correction=json.loads((RH/'v94_rc06/EDITORIAL_OVERRIDE.json').read_text())
    c=correction["changes"][0]
    need(p["master_blob"]==correction["base_master_blob"]==MASTER and correction["event_plan_blob"]==PLAN,"editorial ancestry")
    need(c["event"]==101 and c["record"]==920 and c["group_offset"]==g["offset"]==85 and c["old_es"]==g["es"] and c["new_es"]=="Oye, ¿de verdad vas a hacerlo?","RC06 override")
    advance,encode=layout.font_codec(a["fontB.fnt"],a["fontB.ftd"])
    pages=layout.paginate(c["new_es"],340,101,advance,encode)
    need(len(pages)==1,"single page probe")
    b=b"".join(b"\x01"+encode(s)+b"\0" for s in pages[0])
    need(probe.sha(b)=="0db706ef334563976a8352410a250932fd63d436cd840f2a1766078aefd71ce9","Spanish payload")
    return b,dict(pages=pages,widths=[sum(map(advance,s)) for s in pages[0]],row_bytes=[len(encode(s))+1 for s in pages[0]])
def merge(original,render,redirect):
    bank=probe.BANK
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
    need(len(a)<=bank,"bank collision");a.extend(bytes(bank-len(a)));a.extend(redirect[bank:])
    need(probe.sha(a)=="3a13a1fbadefe832c47c386c4ad5fa4833ce9c4a373b0ab2902fd68d3414c734","merged ELF")
    return bytes(a)
def build(iso,elf,start,out):
    need(probe.fsha(iso)==probe.ISO and not out.exists(),"source or output")
    b=elf.read_bytes();s=start.read_bytes();overlay,q=payload(s)
    renderer=rc05.stride112(rc05.native(b));redirect,p=probe.build_elf(b,probe.record(iso),overlay)
    merged=merge(b,renderer,redirect)
    pos=iso.stat().st_size;need(pos%2048==0,"ISO alignment")
    volume=(pos+len(merged)+2047)//2048
    try:
        shutil.copyfile(iso,out)
        with out.open("r+b") as f:
            f.seek(pos);f.write(merged);f.write(bytes(volume*2048-pos-len(merged)))
            f.seek(49306);f.write(struct.pack("<I",pos//2048)+struct.pack(">I",pos//2048))
            f.seek(49314);f.write(struct.pack("<I",len(merged))+struct.pack(">I",len(merged)))
            f.seek(16*2048+80);f.write(struct.pack("<I",volume)+struct.pack(">I",volume))
            f.seek(511639552);f.write(s);f.write(bytes(5012594-len(s)))
            f.seek(52920);f.write(struct.pack("<I",len(s))+struct.pack(">I",len(s)))
            f.seek(508264448);need(probe.sha(f.read(3362798))=="9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812","SCRIPTPACK readback")
        need(probe.fsha(out)==EXPECTED,"output mismatch")
    except BaseException:
        out.unlink(missing_ok=True);raise
    return {**p,**q,"merged_elf_sha256":probe.sha(merged),"iso_sha256":EXPECTED,"release_allowed":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("iso","elf","start","output"):p.add_argument(n,type=P)
    p.add_argument("--diagnostic",action="store_true",required=True)
    a=p.parse_args();print(json.dumps(build(a.iso,a.elf,a.start,a.output),ensure_ascii=False,indent=2))
