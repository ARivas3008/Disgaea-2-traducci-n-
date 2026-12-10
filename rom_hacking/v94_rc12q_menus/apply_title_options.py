#!/usr/bin/env python3
"""RC12Q menu pilot, exact RC12P input. No proprietary data distributed."""
import argparse,hashlib,json,re,struct,sys,subprocess,tempfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'v93_s01'))
import apply_system as s
RC12P="6b2d7f548e167065ec56587ed8beca5ecf3754f9396900008893a052e31d7160"
START="2e180dce7f34f014692af5a2981f55ebddda74c9f2c1f249be3e8aef599b5135"
DB="e6789528c9ac5d54f36c5fb2dde44ef435771c58833fd8123bbcbc9e7d00a9fd"
# Display-only overrides; all other rows use exact approved historical plan bytes.
DISPLAY={119:"Opciones",479:"Cursor",482:"Anim. aliados",483:"Anim. enemigos",484:"Sí",485:"No",486:"Sistema",489:"Movim.",493:"Texto",500:"Voces",501:"Gritos",502:"Efectos",916:"Empezar",918:"Opciones",921:"Empezar"}
IDS=sorted({119,*range(479,503),916,917,918,921,922})
def need(x,m):
    if not x: raise ValueError(m)
def build(src,dst,report):
    need(s.file_sha(src)==RC12P,"RC12P pin")
    need(not dst.exists() and not report.exists(),"new output only")
    rows=s.iso_members(src)
    name,l,sz,pos=next(x for x in rows if x[0].upper().endswith("/START_JP.LZS"))
    with src.open("rb") as f:
        f.seek(l*2048); start=f.read(sz)
    need(s.sha(start)==START,"START pin")
    raw=s.decode(start); a=s.assets(raw); db=a["InProgramTxtDB.dat"]
    need(s.sha(db)==DB,"DB pin")
    pb=(ROOT/'v93_s01/system_plan.json').read_bytes()
    need(s.sha(pb)==s.PLAN_SHA,"plan pin")
    t=json.loads(pb)["variable"][0]
    ms=list(re.finditer(b"[^\x00]+",db[8:]))
    old=[m.group() for m in ms]
    need(len(old)==len(t["rows"])==1105,"entry count")
    need([[i,m.start()+8] for i,m in enumerate(ms)]==[r[:2] for r in t["rows"]],"offsets")
    sep=bytes.fromhex(t["separator_hex"])
    def pack(items):
        b=db[:8]+b"".join(x+sep for x in items)
        return b+b"\0"*(-len(b)%t["alignment"])
    need(pack(old)==db,"original pack")
    new=old.copy(); entries=[]
    # Historical font private CP932 alias map from plan, not Unicode direct.
    conv={"á":"\ue000","é":"\ue001","í":"\ue002","ó":"\ue003","ú":"\ue004","ñ":"\ue005","ü":"\ue006"}
    for i in IDS:
        enc=bytes.fromhex(t["rows"][i][2])
        if i in DISPLAY: enc="".join(conv.get(c,c) for c in DISPLAY[i]).encode("cp932")
        need(enc and b"\0" not in enc,"encoding")
        new[i]=enc
        entries.append(dict(id=i,jp=old[i].decode("cp932"),es=DISPLAY.get(i,enc.decode("cp932")),encoded=enc.hex(),changed=enc!=old[i]))
    out=pack(new)
    need([m.group() for m in re.finditer(b"[^\x00]+",out[8:])]==new,"roundtrip DB")
    need(all(old[i]==new[i] for i in range(len(old)) if i not in IDS),"unselected rows")
    modified=s.rebuild(raw,{"InProgramTxtDB.dat":out})
    after=s.assets(modified)
    need(all(a[n]==after[n] for n in a if n!="InProgramTxtDB.dat"),"other START members")
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/"compress"
        subprocess.run(["g++","-O3","-std=c++17",str(ROOT/'v93_s02/compress.cpp'),"-o",str(exe)],check=True)
        z=s.encode(start,modified,exe)
    need(s.decode(z)==modified,"LZS roundtrip")
    # Fit within original reserved allocation; do not overlap next resource.
    capacity=5012594
    need(l==249824 and pos==52910 and len(z)<=capacity,"original START allocation")
    shutil.copyfile(src,dst)
    with dst.open("r+b") as f:
        f.seek(l*2048);f.write(z)
        f.seek(pos+10);f.write(struct.pack("<I",len(z))+struct.pack(">I",len(z)))
    actual=s.iso_members(dst)
    need(actual==[(n,ll,len(z) if n==name else size,pp) for n,ll,size,pp in rows],"ISO directory")
    # Compare full ISO outside allowed ranges.
    ranges=sorted([(pos+10,pos+18),(l*2048,l*2048+len(z))])
    with src.open("rb") as f,dst.open("rb") as g:
        cur=0
        for lo,hi in ranges+[(src.stat().st_size,src.stat().st_size)]:
            while cur<lo:
                n=min(4<<20,lo-cur);need(f.read(n)==g.read(n),"external bytes");cur+=n
            f.seek(hi);g.seek(hi);cur=hi
    with dst.open("rb") as f:
        f.seek(l*2048);need(f.read(len(z))==z,"readback")
    q=dict(version="RC12Q menu pilot",base_sha256=RC12P,output_sha256=s.file_sha(dst),start_sha256=s.sha(z),start_size=len(z),db_sha256=s.sha(out),entries=entries,other_start_members_unchanged=True,other_iso_bytes_unchanged=True,dlc_modified=False,release_allowed=False)
    report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in q.items() if k!="entries"},indent=2))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("src",type=Path);ap.add_argument("dst",type=Path);ap.add_argument("report",type=Path)
    v=ap.parse_args();build(v.src,v.dst,v.report)
