#!/usr/bin/env python3
"""RC12R pilot: NPC names/roles. Original audit or exact RC12Q-B integration."""
import argparse, hashlib, json, struct, subprocess, tempfile, sys, shutil
from pathlib import Path
RH=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(RH/'v93_s01'))
import apply_system as s
BASE="4f6693e6c90e1349ae7bd4dc7911829ea03d5bc4d71d31df404378313da5058b"
BASE_START="bf45076f11f03ec995680e93ffd4271130883ee1ecee5392e81c3e99fc165f87"
INNER="ddaac2d49c254c26d699ebcacdd7f2305884bb63a38de7b55918e125f5066bf9"
OUTER="6335e301d60e13ee56b1e45bdee065bd4358772d22926323e5319be0d04e0a9d"
MASTER="95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45"
DISPLAY={"アイテム界屋":"Guía Mundo de Objetos","議会書記官":"Secretaria de Asamblea",
"裏時空の渡し人":"Guía de mapas extra","虹レッド":"Ranger rojo","虹ブルー":"Ranger azul",
"虹イエロー":"Ranger amarillo","虹グリーン":"Ranger verde","虹パープル":"Ranger púrpura"}
ALIASES=dict(zip("áéíóúñ",["f040","f041","f042","f043","f044","f04a"]))
def need(ok,msg):
    if not ok: raise ValueError(msg)
def encode(t):
    return b"".join(bytes.fromhex(ALIASES[c]) if c in ALIASES else c.encode("ascii") for c in t)
def field(b,i,stride,j):
    p=8+i*stride+23*j
    raw=b[p:p+23];a,z,pad=raw.partition(b"\0")
    need(z and not any(pad),"field terminator/padding")
    return p,a
def tables(inner,outer):
    need(s.sha(inner)==INNER and s.sha(outer)==OUTER,"original character tables pin")
    need(len(inner)==8+500*246 and len(outer)==8+396*258,"strides")
    need(struct.unpack_from("<II",inner)==(500,500) and struct.unpack_from("<II",outer)==(396,396),"counts")
    master=(RH.parent/'script/master/GAME_SCRIPT_MASTER.json').read_bytes()
    need(hashlib.sha1(b"blob "+str(len(master)).encode()+b"\0"+master).hexdigest()==MASTER,"master pin")
    mr=next(x["entries"] for x in json.loads(master)["system"] if x["resource"]=="base/char.dat")
    mr={(int(r[0]),int(r[1])):r for r in mr}
    pb=(RH/'v93_s01/system_plan.json').read_bytes()
    need(s.sha(pb)==s.PLAN_SHA,"plan pin")
    pp=next(x["rows"] for x in json.loads(pb)["fixed"] if x["name"]=="char.dat")
    pp={(r[0],r[1]):r for r in pp}
    ni,no=bytearray(inner),bytearray(outer);qa=[]
    for i in range(271,366):
        oi=i if i<303 else None if i<305 else i-2
        for j in range(2):
            r=mr[i,j];p,old=field(inner,i,246,j)
            need(p==int(r[2],16) and old.decode("cp932")==r[3],"inner identity")
            plan=pp[i,j];need(plan[2:4]==[p,23],"plan offset")
            es=DISPLAY.get(r[3],r[4])
            payload=encode(es) if r[3] in DISPLAY else bytes.fromhex(plan[4])
            need(0<len(payload)<23 and b"\0" not in payload,"field capacity")
            need(r[3] in DISPLAY or plan[-1]=="fits","unreviewed overflow")
            if oi is not None:
                op,old2=field(outer,oi,258,j)
                need(old2==old,"external identity")
                no[op:op+23]=payload.ljust(23,b"\0")
            ni[p:p+23]=payload.ljust(23,b"\0")
            qa.append(dict(id=i,outer_id=oi,field=j,jp=r[3],es=es,master=r[4],bytes=len(payload),hex=payload.hex()))
    for before,after,stride,count,ids in [(inner,ni,246,500,set(range(271,366))),
        (outer,no,258,396,set(range(271,364)))]:
        need(before[:8]==after[:8] and len(before)==len(after),"headers/length")
        for i in range(count):
            p=8+i*stride
            need(before[p+46:p+stride]==after[p+46:p+stride],"opaque character stats")
            if i not in ids:need(before[p:p+stride]==after[p:p+stride],"unselected record")
    need(len(qa)==190 and sum(x["outer_id"] is not None for x in qa)==186,"field scope")
    return bytes(ni),bytes(no),qa
def build(src,report,out=None):
    original=s.file_sha(src)==s.ISO_SHA
    need(original if out is None else s.file_sha(src)==BASE,"audit original or exact RC12Q-B")
    need(not report.exists() and (out is None or not out.exists()),"new output only")
    rows=s.iso_members(src)
    def read(name):
        row=next(r for r in rows if r[0].endswith("/"+name))
        with src.open("rb") as f:
            f.seek(row[1]*2048);return row,f.read(row[2])
    sr,st=read("START_JP.LZS");cr,ch=read("CHAR.DAT")
    need(s.sha(st)==(s.START_SHA if original else BASE_START),"START pin")
    raw=s.decode(st);a=s.assets(raw)
    ni,no,qa=tables(a["char.dat"],ch)
    new=s.rebuild(raw,{"char.dat":ni})
    need(s.assets(new)=={**a,"char.dat":ni},"other START members")
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/"compress"
        subprocess.run(["g++","-O3","-std=c++17",str(RH/'v93_s02/compress.cpp'),"-o",str(exe)],check=True)
        z=s.encode(st,new,exe)
    need(s.decode(z)==new,"LZS roundtrip")
    capacity=5012594
    need(sr[1]==249824 and sr[3]==52910 and cr[1]==260448 and len(ch)==len(no),"ISO locations")
    q=dict(mode="original static diagnostic" if original else "RC12Q-B cumulative",source_sha256=s.file_sha(src),
           inner_sha256=s.sha(ni),outer_sha256=s.sha(no),start_sha256=s.sha(z),start_size=len(z),
           capacity=capacity,fits=len(z)<=capacity,fields=qa,runtime_certified=False,release_allowed=False)
    if out is not None:
        need(len(z)<=capacity,"START capacity")
        shutil.copyfile(src,out)
        with out.open("r+b") as f:
            f.seek(sr[1]*2048);f.write(z)
            f.seek(sr[3]+10);f.write(struct.pack("<I",len(z))+struct.pack(">I",len(z)))
            f.seek(cr[1]*2048);f.write(no)
        need(s.iso_members(out)==[(n,l,len(z) if n==sr[0] else size,p) for n,l,size,p in rows],"ISO directory")
        spans=sorted([(sr[3]+10,sr[3]+18),(sr[1]*2048,sr[1]*2048+len(z)),(cr[1]*2048,cr[1]*2048+len(no))])
        with src.open("rb") as f,out.open("rb") as g:
            cur=0
            for lo,hi in spans+[(src.stat().st_size,src.stat().st_size)]:
                while cur<lo:
                    n=min(4<<20,lo-cur);need(f.read(n)==g.read(n),"external bytes");cur+=n
                f.seek(hi);g.seek(hi);cur=hi
            for p,b in [(sr[1]*2048,z),(cr[1]*2048,no)]:
                g.seek(p);need(g.read(len(b))==b,"readback")
        q["output_sha256"]=s.file_sha(out)
    report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("iso",type=Path);p.add_argument("report",type=Path)
    p.add_argument("--output",type=Path,help="Only exact RC12Q-B; omit to audit original")
    a=p.parse_args();build(a.iso,a.report,a.output)
