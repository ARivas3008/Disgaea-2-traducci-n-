#!/usr/bin/env python3
"""Reproducción interna P17A: unificar títulos NPC sobre P17 exacta."""
import argparse, hashlib, pathlib, shutil, struct

BASE = "dc41df8340b716922cbdd71abe4532fe17c4e98c9bce6fdd53b6b6429a4f4c0d"
TARGET = "3e0e53530f3846b03f1e0106aa4a1c8ac69dd5a36a2f84cb72b15dc438835486"
SIZE = 862769152
START = (249824*2048, 4954528, "53f7ec5877c3777114ed9767ccbc1b9cd5e4ce77e5e21a5967f3fffa450a8fab", "48c1bfcf8e9a6806824d12372daeb70dc5d27e32fa40ae6f163399d264f03c7d")
CHAR = (260448*2048, 102176, "c1bd89eb94adde62dde130f04ff15809bd2c49f45acfcc0ccc57ba1cd85ea186", "a4ce24e9abbd41b80c09dd9b158abdba53192a5e104ae64a05be3e444cea07eb")
def require(ok, msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def decode(s):
    size, packed = struct.unpack_from("<II",s,4); m=s[12]
    require(s[:4]==b"dat\0" and packed==len(s)-4,"LZS header")
    out=bytearray(); i=16
    while i<len(s):
        b=s[i]; i+=1
        if b!=m: out.append(b); continue
        d=s[i]; i+=1
        if d==m: out.append(m); continue
        n=s[i]; i+=1
        if d>m: d-=1
        require(0<d<=len(out) and n>0,"LZS reference")
        out.extend((out[-d:]*((n+d-1)//d))[:n])
    require(len(out)==size,"LZS size")
    return bytes(out)
def encode_like(s,old,new):
    require(len(old)==len(new),"raw size")
    m=s[12]; out=bytearray(s[:16]); i=16; p=0; esc=bytes([m])
    while i<len(s):
        j=i; b=s[i]; i+=1
        if b!=m: n=1; ok=new[p]==b
        else:
            d=s[i]; i+=1
            if d==m: n=1; ok=new[p]==m
            else:
                n=s[i]; i+=1
                if d>m: d-=1
                ok=new[p:p+n]==new[p-d:p-d+n]
        out.extend(s[j:i] if ok else new[p:p+n].replace(esc,esc*2)); p+=n
    require(p==len(new),"raw traversal")
    struct.pack_into("<I",out,8,len(out)-4)
    require(decode(out)==new,"roundtrip")
    return bytes(out)
def change(b,stride,i,old,new):
    p=8+i*stride+23
    require(len(new)<23 and b[p:p+23].split(b"\0")[0]==old,"title mismatch")
    b[p:p+23]=new.ljust(23,b"\0")
def build_start(s):
    raw=decode(s); out=bytearray(raw); count=struct.unpack_from("<I",raw)[0]
    h=16+32*count; p=h
    for i in range(count):
        t=16+32*i; end=h+struct.unpack_from("<I",raw,t)[0]
        if raw[t+4:t+32].split(b"\0")[0]==b"char.dat":
            require(end-p==123008,"char.dat size")
            c=bytearray(raw[p:end]); change(c,246,286,b"Cartera",b"Cartero"); out[p:end]=c
            return encode_like(s,raw,bytes(out))
        p=end
    raise ValueError("missing char.dat")
def build_char(s):
    b=bytearray(s)
    change(b,258,232,b"Drag\xf0Cn asceta",b"Drag\xf0Cn inmortal")
    change(b,258,235,b"Drag\xf0Cn de luz",b"Drag\xf0Cn luminoso")
    change(b,258,286,b"Cartera",b"Cartero")
    return bytes(b)
def rebuild(src,dst):
    require(src.resolve()!=dst.resolve() and not dst.exists(),"new destination required")
    require(src.stat().st_size==SIZE and fsha(src)==BASE,"P17 ISO mismatch")
    changes=[]
    with src.open("rb") as f:
        for (off,n,before,after),fn in [(START,build_start),(CHAR,build_char)]:
            f.seek(off); s=f.read(n); require(sha(s)==before,"input asset SHA")
            t=fn(s); require(len(t)==n and sha(t)==after,"output asset SHA")
            changes.append((off,t))
    tmp=dst.with_name(dst.name+".partial"); require(not tmp.exists(),"temporary exists")
    try:
        shutil.copyfile(src,tmp)
        with tmp.open("r+b") as f:
            for off,t in changes: f.seek(off); f.write(t)
        require(tmp.stat().st_size==SIZE and fsha(tmp)==TARGET,"output ISO mismatch")
        tmp.rename(dst)
    except BaseException:
        tmp.unlink(missing_ok=True); raise
    return TARGET
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p17",type=pathlib.Path); p.add_argument("output",type=pathlib.Path)
    a=p.parse_args(); print(rebuild(a.p17,a.output))
