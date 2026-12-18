#!/usr/bin/env python3
"""Reconstruct an authenticated target from our cumulative VCDIFF (no original game data provided)."""
import sys, hashlib, mmap
from pathlib import Path
from build_v import spans
with open(sys.argv[1],'rb') as f:
 src=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
 delta=Path(sys.argv[2]).read_bytes();h=hashlib.sha256()
 with open(sys.argv[3],'wb') as out:
  for q,n,dp,sr in spans(delta):
   b=delta[dp:dp+n] if dp is not None else src[sr:sr+n];out.write(b);h.update(b)
 print(h.hexdigest())
