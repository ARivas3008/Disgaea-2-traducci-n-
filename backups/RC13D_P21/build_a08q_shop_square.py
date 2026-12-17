#!/usr/bin/env python3
"""A08Q reproducible composition: apply exact EBOOT delta to ADD spans of A08P VCDIFF."""
import hashlib, gzip, io, pathlib, struct, sys
BASE="c3de8d2d5b922888077cd8128ece1f072d09fccabf0ca9756e09b353040ea69d"
TARGET="9b0d6088e578df90ef2c75a5e2c0db4f3f80348aa44adb2802298e580d822de4"
E0="1f5d32759807335e8b4e64f6ddd664e8853c0ce30c548ad51ff7e3e07374b680"
E1="7b2b494b9304aceb6781caf41ea8bc96efcede39c3dabd06476b44ad37ebb19c"
DELTA="de8d00f5a7e0df05d7c20678929bd82bb3547b2f730669bef7d1601a547e906c"
OFF=859052032
SIZE=3745216
def sha(b):return hashlib.sha256(b).hexdigest()
def rv(f):
    v=0
    while True:
        b=f.read(1)[0];v=v*128+(b&127)
        if b<128:return v
def spans(raw):
    f=io.BytesIO(raw);assert f.read(5)==b"\xd6\xc3\xc4\0\0"
    target=0;covered=0
    while flag:=f.read(1):
        assert flag in (b"\0",b"\1")
        if flag==b"\1":rv(f);rv(f)
        n=rv(f);start=f.tell();w=io.BytesIO(f.read(n))
        tl=rv(w);assert w.read(1)==b"\0"
        dl,il,al=(rv(w) for _ in range(3));dataoff=start+w.tell()
        d,i,a=[io.BytesIO(w.read(k)) for k in (dl,il,al)]
        count=0
        while op:=i.read(1):
            k=rv(i);lo=max(target+count,OFF);hi=min(target+count+k,OFF+SIZE)
            if op==b"\1":
                pos=dataoff+d.tell();assert len(d.read(k))==k
                if lo<hi:
                    yield pos+lo-target-count,lo-OFF,hi-lo
                    covered+=hi-lo
            elif op==b"\x13":rv(a);assert lo>=hi
            else:raise ValueError(op)
            count+=k
        assert count==tl and not d.read(1) and not a.read(1)
        target+=tl
    assert covered==SIZE and target==862797824
def apply(base,delta):
    assert sha(base)==BASE and sha(delta)==DELTA
    ss=list(spans(base));old=bytearray(SIZE)
    for pos,o,n in ss:old[o:o+n]=base[pos:pos+n]
    assert sha(old)==E0
    f=io.BytesIO(gzip.decompress(delta));assert f.read(6)==b"D2DP1\0"
    new=bytearray()
    while (op:=f.read(1))!=b"\0":
        if op==b"\1":
            a,n=struct.unpack("<QI",f.read(12));assert a+n<=len(old);new.extend(old[a:a+n])
        elif op==b"\2":
            n=struct.unpack("<I",f.read(4))[0];b=f.read(n);assert len(b)==n;new.extend(b)
        else:raise ValueError(op)
    assert not f.read() and len(new)==SIZE and sha(new)==E1
    out=bytearray(base)
    for pos,o,n in ss:out[pos:pos+n]=new[o:o+n]
    assert sha(out)==TARGET
    return out
if __name__=="__main__":
    base=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
    delta=pathlib.Path(__file__).parent/"deltas"/"a08q_shop_square.d2p.gz"
    result=apply(base.read_bytes(),delta.read_bytes())
    with out.open("xb") as f:f.write(result)
