#!/usr/bin/env python3
"""Build an RFC 3284 VCDIFF patch using the cumulative P20 base delta as a source map.
Only default-table ADD and COPY/SELF are emitted, with bounded source windows.
"""
import argparse, gzip, hashlib, mmap, pathlib, struct

ORIGINAL="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
TARGET="fc7d6eca345e6932ad6ff3f3172977c04994186cf67f476908156849a486a824"
BASE_DELTA="7878612e110d8b621311b7fe01dbb5c77e9a44ae8aceb4b80e1028cdc932d164"
WINDOW=4*1024*1024
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def vint(n):
    assert n>=0
    v=[n&127];n>>=7
    while n:v.append((n&127)|128);n>>=7
    return bytes(reversed(v))
def mapping(delta):
    assert sha(delta)==BASE_DELTA
    d=gzip.decompress(delta.read_bytes());assert d[:6]==b"D2DP1\0"
    pos=0;i=6
    while d[i]:
        op=d[i];i+=1
        if op==1:
            off,n=struct.unpack_from("<QI",d,i);i+=12
        elif op==2:
            n=struct.unpack_from("<I",d,i)[0];i+=4+n;off=None
        else:raise ValueError(op)
        yield pos,n,off
        pos+=n
    assert i+1==len(d) and pos==862767104
    yield pos,862769152-pos,None
def emit(f,new,old=None,srcpos=0):
    data=bytearray();ins=bytearray();addr=bytearray()
    def add(lo,hi):
        if hi>lo:
            ins.extend(b"\x01"+vint(hi-lo));data.extend(new[lo:hi])
    def copy(lo,hi):
        if hi>lo:
            ins.extend(b"\x13"+vint(hi-lo));addr.extend(vint(lo))
    if old is None:add(0,len(new))
    elif new==old:copy(0,len(new))
    else:
        start=0;kind=None
        for j in range(0,len(new),64):
            same=new[j:j+64]==old[j:j+64]
            if kind is None:kind=same
            elif same!=kind:
                (copy if kind else add)(start,j);start=j;kind=same
        (copy if kind else add)(start,len(new))
    source=b"\x01"+vint(len(old))+vint(srcpos) if old is not None else b"\x00"
    body=vint(len(new))+b"\x00"+vint(len(data))+vint(len(ins))+vint(len(addr))+data+ins+addr
    f.write(source+vint(len(body))+body)
def build(source,target,delta,patch):
    assert sha(source)==ORIGINAL and sha(target)==TARGET and not patch.exists()
    with source.open("rb") as af,target.open("rb") as bf,patch.open("xb") as f,mmap.mmap(af.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(bf.fileno(),0,access=mmap.ACCESS_READ) as b:
        f.write(b"\xd6\xc3\xc4\x00\x00")
        for pos,n,off in mapping(delta):
            for j in range(0,n,WINDOW):
                size=min(WINDOW,n-j)
                new=b[pos+j:pos+j+size]
                old=None if off is None else a[off+j:off+j+size]
                assert len(new)==size and (old is None or len(old)==size)
                emit(f,new,old,0 if off is None else off+j)
    print(sha(patch),patch.stat().st_size)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("source","target","base_delta","patch"):p.add_argument(name,type=pathlib.Path)
    x=p.parse_args();build(x.source,x.target,x.base_delta,x.patch)
