#!/usr/bin/env python3
"""Independent A08B resource test: requires original JP START or verified JP ISO.
Does not produce an ISO, export copyrighted resources, or certify PPSSPP.
"""
import argparse, hashlib, pathlib, runpy, struct, subprocess, tempfile
from anm9001_fixed_graph import compose, require
HERE=pathlib.Path(__file__).resolve().parent
R=runpy.run_path(str(HERE.parent/"RC13D_P20"/"rebuild.py"))
JP="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
START_SHA="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"
BLOCK_SHA="e29bfb7fef2f15347c48b7eaa3a03f1c5c6cc3014e7a5184c593d1bfe69ccca2"
TARGET="e96dada83a08fb70e6cc705dfc39c96efe350952942789f60ffe5b20b92c39d3"
CAP=5013504
def verify(source):
    if source.stat().st_size==854360064:
        require(R["file_sha"](source)==JP,"JP ISO mismatch")
        with source.open("rb") as f:
            f.seek(249824*2048); s=f.read(5012594)
    else:
        require(source.stat().st_size==5012594,"input is not JP START")
        s=source.read_bytes()
    require(R["sha"](s)==START_SHA,"START hash mismatch")
    raw=R["decode"](s); ms=R["inner"](raw); y=ms["anm0000.dat"]
    match=[(k,o,b) for k,o,b in R["blocks"](y) if b[:2]==struct.pack("<H",9001)]
    require(len(match)==1,"ANM 9001 missing")
    k,o,b=match[0]; new=compose(b)
    require(R["sha"](new)==BLOCK_SHA,"A08 block mismatch")
    ny=y[:o-4]+struct.pack("<I",len(new)+4)+new+y[o+len(b):]
    before=list(R["blocks"](y)); after=list(R["blocks"](ny))
    require(len(before)==len(after)==73 and all(a[2]==z[2] for a,z in zip(before,after) if a[0]!=k),"neighbor ANM changed")
    hs=16+32*len(ms); out=bytearray(raw[:hs])
    for i,(name,member) in enumerate(ms.items()):
        out.extend(ny if name=="anm0000.dat" else member)
        struct.pack_into("<I",out,16+32*i,len(out)-hs)
    with tempfile.TemporaryDirectory() as td:
        exe=pathlib.Path(td)/"compress_opt"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"compress_opt.cpp"),"-o",str(exe)],check=True)
        body=subprocess.run([str(exe),str(s[12])],input=out,stdout=subprocess.PIPE,check=True).stdout
    packed=bytearray(s[:16])+body
    struct.pack_into("<II",packed,4,len(out),len(packed)-4)
    require(len(packed)==4937453 and R["sha"](packed)==TARGET,"compressed START mismatch")
    require(R["decode"](packed)==out,"roundtrip mismatch")
    nm=R["inner"](out)
    require(len(nm)==21 and nm.keys()==ms.keys() and all(nm[i]==ms[i] for i in ms if i!="anm0000.dat"),"neighbor member changed")
    require(len(packed)<=CAP,"allocation exceeded")
    print(f"PASS: {len(packed)} bytes, {CAP-len(packed)} free, SHA-256 {TARGET}")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=pathlib.Path)
    require(__debug__,"assertions required")
    verify(p.parse_args().source)
