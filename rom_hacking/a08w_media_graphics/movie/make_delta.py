#!/usr/bin/env python3
"""Create a sector-based VCDIFF from original and edited PMF; verified roundtrip."""
import pathlib,sys,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from build_v import V,spans
a=pathlib.Path(sys.argv[1]).read_bytes()
b=pathlib.Path(sys.argv[2]).read_bytes()
assert len(a)==len(b) and len(a)%2048==0
out=bytearray(bytes.fromhex('d6c3c40000'))
for base in range(0,len(a),4*1024*1024):
    end=min(len(a),base+4*1024*1024)
    data=bytearray();instr=bytearray();addr=bytearray();s=base
    while s<end:
        equal=a[s:s+2048]==b[s:s+2048];e=s+2048
        while e<end and (a[e:e+2048]==b[e:e+2048])==equal:e+=2048
        if equal:instr.extend(b'\x13'+V(e-s));addr.extend(V(s-base))
        else:instr.extend(b'\x01'+V(e-s));data.extend(b[s:e])
        s=e
    body=V(end-base)+b'\0'+V(len(data))+V(len(instr))+V(len(addr))+data+instr+addr
    out.extend(b'\x01'+V(end-base)+V(base)+V(len(body))+body)
rebuilt=b''.join(out[dp:dp+n] if dp is not None else a[s:s+n] for q,n,dp,s in spans(out))
assert rebuilt==b
pathlib.Path(sys.argv[3]).write_bytes(out)
print(len(out),hashlib.sha256(out).hexdigest())
