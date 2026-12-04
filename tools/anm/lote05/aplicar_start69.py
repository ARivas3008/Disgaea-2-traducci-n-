#!/usr/bin/env python3
"""Apply/reverse ANM05 decoded START member delta; no recompression or ISO edit."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def apply(data,d,reverse=False):
    a,b=("modified","original") if reverse else ("original","modified")
    if sha(data)!=d["member_sha256_"+a]:raise ValueError("unexpected member hash")
    o,n=d["offset"],d["size"]
    if not 0<=o<=o+n<=len(data):raise ValueError("invalid bounds")
    old=data[o:o+n];delta=zlib.decompress(base64.b64decode(d["xor_zlib_base64"],validate=True))
    if len(delta)!=n or sha(old)!=d["sha256_"+a]:raise ValueError("invalid plane")
    new=bytes(x^y for x,y in zip(old,delta))
    out=data[:o]+new+data[o+n:]
    if sha(new)!=d["sha256_"+b] or sha(out)!=d["member_sha256_"+b]:raise ValueError("target hash mismatch")
    return out
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("member",type=Path);p.add_argument("delta",type=Path);p.add_argument("output",type=Path);p.add_argument("--reverse",action="store_true")
    a=p.parse_args()
    if a.output.exists() or a.output.resolve()==a.member.resolve():raise ValueError("output must be new")
    a.output.write_bytes(apply(a.member.read_bytes(),json.loads(a.delta.read_text(encoding="utf-8")),a.reverse))
