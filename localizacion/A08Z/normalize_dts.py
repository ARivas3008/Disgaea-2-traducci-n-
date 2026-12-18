#!/usr/bin/env python3
"""Normalize only reencoded song PES DTS to PTS (no B-frames)."""
import sys,pathlib,hashlib
from audit_pmf import getgroups
def sha(x):return hashlib.sha256(x).hexdigest()
src=pathlib.Path(sys.argv[1]).read_bytes();assert sha(src)=='034937abd3910c156880b8130d078ab7b12e26bb4bedeab0ea54a964e6325319'
b=[src[i:i+2048] for i in range(0,len(src),2048)];gs,n=getgroups(b);assert n==3300
count=0
for g in gs:
 if not 1020<=g['frame']<=2810:continue
 for i,q in g['slots']:
  z=b[i]
  if z[q+7]&0xc0==0xc0:
   s=bytearray(z);t=z[q+9:q+14];s[q+14:q+19]=bytes([0x10|(t[0]&0xf)])+t[1:];b[i]=bytes(s);count+=1
out=b''.join(b);assert count==130 and sha(out)=='eb0c27ca1cc79130fe85210ed6b3914c133c9db821c45a5ead71bfd1a5b1bfe8'
pathlib.Path(sys.argv[2]).write_bytes(out)
