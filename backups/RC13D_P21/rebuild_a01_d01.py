#!/usr/bin/env python3
"""P21: isolated Geo correction (A01) and native ANM control (D01).
Requires exact P20 ISO, V93-S02 compressor, and for D01 the original JP START
read from the original ISO (or a prefix with that exact member).
Neither candidate is approved for distribution.
"""
import argparse, pathlib, runpy, struct, shutil, subprocess
R=runpy.run_path(str(pathlib.Path(__file__).resolve().parent.parent/"RC13D_P20"/"rebuild.py"))
P20="fc7d6eca345e6932ad6ff3f3172977c04994186cf67f476908156849a486a824"
START_SHA="2e4a8ba4f50a606e3c1d17c5951a56f115c9c28c0696791fda31a27ce50f653d"
EB_SHA="de7241ea0969596c20965fe16e16f6ce2e3b4e75be4d9979e1daec32b4ae8edd"
JP_START_SHA="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"
A01="4704c83effa75ccc59a41ff03b9ac8794c0ea38eb3cde0793e1990c8ae8e683b"
D01="e6aecccf259150528a795a7f4913659313de1bd37a394ea992030491a2cbd064"
def read(p,o,n):
    with p.open("rb") as f:f.seek(o);v=f.read(n)
    assert len(v)==n
    return v
def db_records(b):
    pos=8
    for k in range(struct.unpack_from("<I",b)[0]):
        e=b.find(b"\0\0",pos);assert e>=0
        yield k,pos,b[pos:e]
        pos=e+2
def replace_members(s,replacements,compressor):
    raw=R["decode"](s);ms=R["inner"](raw)
    n=struct.unpack_from("<I",raw)[0];hs=16+32*n
    out=bytearray(raw[:hs])
    for i,(name,old) in enumerate(ms.items()):
        out.extend(replacements.get(name,old))
        struct.pack_into("<I",out,16+32*i,len(out)-hs)
    body=subprocess.run([str(compressor.resolve()),str(s[12])],input=out,stdout=subprocess.PIPE,check=True).stdout
    packed=bytearray(s[:16])+body
    struct.pack_into("<II",packed,4,len(out),len(packed)-4)
    assert R["decode"](packed)==out and len(packed)<=5013504
    assert R["inner"](out)=={k:replacements.get(k,v) for k,v in ms.items()}
    return bytes(packed)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["A01","D01"])
    for k in ("p20","output","compressor"):p.add_argument(k,type=pathlib.Path)
    p.add_argument("--jp",type=pathlib.Path)
    a=p.parse_args()
    assert R["file_sha"](a.p20)==P20 and not a.output.exists()
    s=read(a.p20,511639552,4963019);assert R["sha"](s)==START_SHA
    ms=R["inner"](R["decode"](s));exe=None
    if a.mode=="A01":
        eb=read(a.p20,859052032,3715696);assert R["sha"](eb)==EB_SHA
        old=(0x3c020897,0x00171880,0x244248ac,0x00431021,0x0e244856,0x8c440000,0x00402821,0x0e20459c,0x27a40040,0x0e244856,0x24040327,0x00402821,0x0e204558,0x27a40040)
        perm=(9,10,11,7,8,0,1,2,3,4,5,6,12,13)
        exe=bytearray(eb)
        for off in (0x10b310,0x10b428):
            assert struct.unpack_from("<14I",eb,off)==old
            struct.pack_into("<14I",exe,off,*(old[i] for i in perm))
        db=ms["InProgramTxtDB.dat"]
        assert R["sha"](db)=="6292f2df3553b85cebe4d17a092e1743b8e4062fccf1ca23e6a5e49ec837946a"
        prev=list(db_records(db));assert prev[807]==(807,18051,b"Panel")
        assert db[-1:]==b"\0"
        new=db[:18056]+b" "+db[18056:-1]
        nxt=list(db_records(new))
        assert len(new)==len(db) and len(nxt)==len(prev)==1105
        assert all(x[2]==y[2] for x,y in zip(prev,nxt) if x[0]!=807)
        assert nxt[807][2]==b"Panel "
        assert [nxt[807][2]+nxt[i][2] for i in range(318,326)]==[b"Panel "+c for c in (b"Rojo",b"Verde",b"Azul",b"Amarillo",b"Morado",b"Celeste",b"Blanco",b"Negro")]
        ns=replace_members(s,{"InProgramTxtDB.dat":new},a.compressor)
        assert R["sha"](ns)=="ab5bd8bb137d973494cff93946e93e2335fd9d8b83fcfa6068991a3766a6f60c"
        assert R["sha"](exe)=="9e7e89ae6950455d15adf2c45cf6b676cb7682ea8003d76b6c9b4792f88ba133"
        target=A01
    else:
        assert a.jp is not None
        jp=read(a.jp,511639552,5012594);assert R["sha"](jp)==JP_START_SHA
        native=R["inner"](R["decode"](jp))["anm0000.dat"]
        y=ms["anm0000.dat"]
        _,_,b0=next((k,o,b) for k,o,b in R["blocks"](native) if struct.unpack_from("<H",b)[0]==9001)
        k,o,b1=next((k,o,b) for k,o,b in R["blocks"](y) if struct.unpack_from("<H",b)[0]==9001)
        assert R["sha"](b0)=="9e15e7d942d64e4a0df066d07ab33a78050c98c8aaa23098313fb0015414175f"
        assert R["sha"](b1)=="de3755ddfcd43705af8252f681def2f4b126720ec47fdf1657a5db47e25b20c3"
        ny=y[:o-4]+struct.pack("<I",len(b0)+4)+b0+y[o+len(b1):]
        assert len(list(R["blocks"](ny)))==73
        assert all(x[2]==z[2] for x,z in zip(R["blocks"](y),R["blocks"](ny)) if x[0]!=k)
        ns=replace_members(s,{"anm0000.dat":ny},a.compressor)
        assert R["sha"](ns)=="8747134d20d3637886193b804e7e8d5a3a195e65fdf20f8f267bcaf1471851a6"
        target=D01
    tmp=a.output.with_name(a.output.name+".partial");assert not tmp.exists()
    try:
        shutil.copyfile(a.p20,tmp)
        with tmp.open("r+b") as f:
            f.seek(511639552);f.write(ns)
            f.seek(52920);f.write(struct.pack("<I",len(ns))+struct.pack(">I",len(ns)))
            if exe is not None:f.seek(859052032);f.write(exe)
        assert R["file_sha"](tmp)==target
        tmp.rename(a.output)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    print(target)
if __name__=="__main__":main()
