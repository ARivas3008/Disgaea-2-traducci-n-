#!/usr/bin/env python3
"""A08 experimental; apply fixed-graph ANM to exact A07 only.
Requires original JP ISO or exact JP START, and compiled native LZS compressor.
Use compress_opt.cpp for A08B. No DLC edits.
"""
import argparse, pathlib, struct, runpy, hashlib, shutil, os
from anm9001_fixed_graph import compose, require
R=runpy.run_path(str(pathlib.Path(__file__).resolve().parent.parent/"RC13D_P20"/"rebuild.py"))
A=runpy.run_path(str(pathlib.Path(__file__).resolve().parent/"rebuild_a02_a03.py"))
JP="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
A07="e01cacafe1f073b6f2022284d060610ae11a661ba2d9989ed0b13bb28e64ac6b"
OLD="6399dd8a7ac7f66a3e54567d741fa84d8176ea82c40b4fe759e89f3a368f3fad"
NEW="e29bfb7fef2f15347c48b7eaa3a03f1c5c6cc3014e7a5184c593d1bfe69ccca2"
START=249824*2048
SIZE_OFF=52920
def read(p,o,n):
    with p.open("rb") as f:f.seek(o);b=f.read(n)
    require(len(b)==n,"short read")
    return b
def find(y):
    matches=[(k,o,b) for k,o,b in R["blocks"](y) if b[:2]==struct.pack("<H",9001)]
    require(len(matches)==1,"ANM 9001 missing or ambiguous")
    return matches[0]
def replace(s,new,compressor):
    ms=R["inner"](R["decode"](s));y=ms["anm0000.dat"]
    k,o,b=find(y);require(R["sha"](b)==OLD,"A07 ANM mismatch")
    require(R["sha"](new)==NEW,"new ANM mismatch")
    ny=y[:o-4]+struct.pack("<I",len(new)+4)+new+y[o+len(b):]
    a=list(R["blocks"](y));z=list(R["blocks"](ny))
    require(len(a)==len(z)==73 and all(x[2]==v[2] for x,v in zip(a,z) if x[0]!=k),"neighbor ANM changed")
    ns=A["replace_start"](s,{"anm0000.dat":ny},compressor)
    nm=R["inner"](R["decode"](ns))
    require(ms.keys()==nm.keys() and all(ms[i]==nm[i] for i in ms if i!="anm0000.dat"),"other START member changed")
    require(find(nm["anm0000.dat"])[2]==new and len(ns)<=5013504,"reinserted block/size")
    return ns
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("jp","a07","output","compressor"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args()
    require(not os.environ.get("PYTHONOPTIMIZE") and __debug__,"assertions required")
    require(not a.output.exists(),"output exists")
    require(a.a07.stat().st_size==862769152 and R["file_sha"](a.a07)==A07,"A07 mismatch")
    if a.jp.stat().st_size==854360064:
        require(R["file_sha"](a.jp)==JP,"JP mismatch")
        original=read(a.jp,START,5012594)
    else:
        require(a.jp.stat().st_size==5012594,"input is neither JP ISO nor exact-size START")
        original=a.jp.read_bytes()
    require(R["sha"](original)=="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18","JP START mismatch")
    native=find(R["inner"](R["decode"](original))["anm0000.dat"])[2]
    new=compose(native)
    le,be=struct.unpack("<II",read(a.a07,SIZE_OFF,8))
    require(le==int.from_bytes(be.to_bytes(4,"little"),"big"),"ISO9660 length mismatch")
    s=read(a.a07,START,le)
    ns=replace(s,new,a.compressor)
    tmp=a.output.with_name(a.output.name+".partial")
    require(not tmp.exists(),"temporary exists")
    try:
        shutil.copyfile(a.a07,tmp)
        with tmp.open("r+b") as f:
            f.seek(START);f.write(ns)
            f.seek(SIZE_OFF);f.write(struct.pack("<I",len(ns))+struct.pack(">I",len(ns)))
        require(tmp.stat().st_size==a.a07.stat().st_size,"ISO size changed")
        # Verify all ranges outside the two allowed writes.
        skip=sorted([(SIZE_OFF,SIZE_OFF+8),(START,START+len(ns))])
        with a.a07.open("rb") as f,tmp.open("rb") as g:
            at=0
            for lo,hi in skip+[(tmp.stat().st_size,tmp.stat().st_size)]:
                while at<lo:
                    n=min(1048576,lo-at)
                    require(f.read(n)==g.read(n),"unrelated ISO bytes changed");at+=n
                f.seek(hi);g.seek(hi);at=hi
        require(read(tmp,START,len(ns))==ns,"write verification")
        print("A08 candidate SHA-256:",R["file_sha"](tmp),flush=True)
        os.link(tmp,a.output);tmp.unlink()
    except BaseException:
        tmp.unlink(missing_ok=True);raise
if __name__=="__main__":main()
