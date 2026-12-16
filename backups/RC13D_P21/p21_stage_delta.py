"""Bounded, equal-size ISO stage delta generator for the historical Go engine."""
import gzip, hashlib, struct
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
def digest(p):
    with Path(p).open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def delta(old,new):
    require(len(old)==len(new) and 0<len(old)<=1048576,"invalid row size")
    out=bytearray(b"D2DP1\0")
    # Preserve identical 64-byte runs; literals contain changed runs only.
    for lo in range(0,len(old),64):
        hi=min(len(old),lo+64)
        if old[lo:hi]==new[lo:hi]:
            out.extend(b"\1"+struct.pack("<QI",lo,hi-lo))
        else:
            out.extend(b"\2"+struct.pack("<I",hi-lo)+new[lo:hi])
    out.extend(b"\0")
    return gzip.compress(out,mtime=0)
def apply(old,packed):
    raw=gzip.decompress(packed)
    require(raw[:6]==b"D2DP1\0","bad header")
    i=6;out=bytearray()
    while i<len(raw):
        op=raw[i];i+=1
        if op==0:
            require(i==len(raw) and len(out)==len(old),"bad end")
            return bytes(out)
        if op==1:
            off,n=struct.unpack_from("<QI",raw,i);i+=12
            require(0<n<=len(old)-off,"copy outside row")
            out.extend(old[off:off+n])
        elif op==2:
            n=struct.unpack_from("<I",raw,i)[0];i+=4
            require(0<n<=len(raw)-i,"literal outside delta")
            out.extend(raw[i:i+n]);i+=n
        else: raise ValueError("bad operation")
        require(len(out)<=len(old),"output overflow")
    raise ValueError("missing terminator")
def stage(old,new,name,expected_old,expected_new,block=65536):
    """Return a Go Stage and its delta assets; check entire reconstructed stream."""
    old,new=Path(old),Path(new)
    require(old.stat().st_size==new.stat().st_size,"ISO size changed")
    require(0<block<=1048576,"invalid block")
    require(name.isascii() and name.replace("_","").isalnum(),"invalid stage name")
    require(digest(old)==expected_old and digest(new)==expected_new,"ISO hash mismatch")
    rows=[];assets={};h=hashlib.sha256();off=0
    with old.open("rb") as a,new.open("rb") as b:
        while x:=a.read(block):
            y=b.read(len(x));require(len(y)==len(x),"target truncated")
            if x==y:h.update(x)
            else:
                d=delta(x,y);z=apply(x,d);require(z==y,"roundtrip")
                key=f"{name.lower()}_{off:08x}.d2p.gz"
                assets[key]=d
                rows.append(dict(name=key,offset=off,source_bytes=len(x),target_bytes=len(y),source_sha256=sha(x),target_sha256=sha(y),delta=key,delta_sha256=sha(d),size_offset=0,source_size_value=0,size_value=0))
                h.update(z)
            off+=len(x)
        require(not b.read(1),"target trailing bytes")
    require(h.hexdigest()==expected_new and rows,"stage hash mismatch or no changes")
    return dict(name=name,sha=expected_new,rows=rows),assets
