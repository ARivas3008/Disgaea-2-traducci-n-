#!/usr/bin/env python3
"""Reconstruct experimental P17B from exact P17A. Requires user-owned ISO."""
import argparse, pathlib, struct, shutil, hashlib, runpy
BASE="3e0e53530f3846b03f1e0106aa4a1c8ac69dd5a36a2f84cb72b15dc438835486"
TARGET="5f9f9907ceca671ee4d06b6a6cff3911e06b0a85d007750faef04c97276c421c"
SIZE=862769152
prior=runpy.run_path(str(pathlib.Path(__file__).resolve().parent.parent/"RC13D_P17A_NPC"/"rebuild.py"))
decode=prior["decode"]; encode_like=prior["encode_like"]
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def rebuild(src,dst):
    require(src.resolve()!=dst.resolve() and not dst.exists(),"new destination required")
    require(src.stat().st_size==SIZE and fsha(src)==BASE,"P17A mismatch")
    with src.open("rb") as f:
        f.seek(511639552);old=f.read(4954528)
        f.seek(859052032);elf=bytearray(f.read(3715632))
        f.seek(52920);size=f.read(8)
    require(sha(old)=="48c1bfcf8e9a6806824d12372daeb70dc5d27e32fa40ae6f163399d264f03c7d","START hash")
    require(sha(elf)=="08dacd31083cfffc12f51c848a4f4ca274254407c78490be756792031c0823f6","EBOOT hash")
    require(size==struct.pack("<I",len(old))+struct.pack(">I",len(old)),"directory length")
    raw=decode(old);new=bytearray(raw);count=struct.unpack_from("<I",raw)[0];h=16+32*count;p=h
    for i in range(count):
        t=16+32*i;end=h+struct.unpack_from("<I",raw,t)[0]
        if raw[t+4:t+32].split(b"\0")[0]==b"char.dat":
            require(end-p==123008,"char.dat size")
            for idx,off,before,after in [(448,0,b"Directora",b"Director"),(448,23,b"Directora competente",b"Director competente"),(455,0,b"Casera",b"Casero"),(476,0,b"Directora",b"Director")]:
                k=p+8+idx*246+off
                require(new[k:k+23].split(b"\0")[0]==before,"record mismatch")
                new[k:k+23]=after.ljust(23,b"\0")
            break
        p=end
    else:raise ValueError("missing char.dat")
    packed=encode_like(old,raw,bytes(new))
    require(len(packed)==4954563 and sha(packed)=="78a09e4e19d4855f149617a9dc32f6e3854d881067e24277a7d7b5b2a80b6c43","new START hash")
    slot=1637104
    require(elf[slot:slot+112].split(b"\0")[0]==b"Administradora de la pensi\xf0Cn","bank title")
    elf[slot:slot+112]=b"Administrador de la pensi\xf0Cn".ljust(112,b"\0")
    require(elf[3715444:3715448]==struct.pack("<HH",25,166),"width table")
    struct.pack_into("<H",elf,3715446,159)
    require(sha(elf)=="4dc652fd5fe7113950592e6eef3af9df77f7997418bc85edeb62cf7491af34fd","new EBOOT hash")
    tmp=dst.with_name(dst.name+".partial");require(not tmp.exists(),"temporary exists")
    try:
        shutil.copyfile(src,tmp)
        with tmp.open("r+b") as f:
            f.seek(511639552);f.write(packed)
            f.seek(52920);f.write(struct.pack("<I",len(packed))+struct.pack(">I",len(packed)))
            f.seek(859052032);f.write(elf)
        require(tmp.stat().st_size==SIZE and fsha(tmp)==TARGET,"target hash")
        tmp.rename(dst)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    return TARGET
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("p17a",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();print(rebuild(a.p17a,a.output))
