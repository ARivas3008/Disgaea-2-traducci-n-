#!/usr/bin/env python3
"""RC10D: three interventions of event 101, isolated diagnostic."""
import argparse,hashlib,json,pathlib,shutil,struct,sys
import multi_overlay as probe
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
    need(probe.sha(a)=="ce908022ee79a8516ae69237580d6866d895d717e55031072a6defa16f35e046","merged ELF")
    return bytes(a)
def build(iso,elf,start,out):
    need(probe.fsha(iso)==probe.ISO and not out.exists(),"source or output")
    b=elf.read_bytes();s=start.read_bytes();body=probe.record(iso)
    entries,reports=payloads(s,body)
    redirect,q=probe.build_elf(b,body,entries)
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
        h=probe.fsha(out);need(h=="e87674c7b94f4ab41c7f945719cfe2d564634e6ae6e74dc431f4b15124ea450b","ISO output")
    except BaseException:
        out.unlink(missing_ok=True);raise
    return {**q,"groups":reports,"iso_sha256":h,"merged_elf_sha256":probe.sha(merged),"release_allowed":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("iso","elf","start","output"):p.add_argument(n,type=P)
    p.add_argument("--diagnostic",action="store_true",required=True)
    a=p.parse_args();print(json.dumps(build(a.iso,a.elf,a.start,a.output),ensure_ascii=False,indent=2))
