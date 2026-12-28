#!/usr/bin/env python3
"""Private test fixtures only: preserve actual post-vote state and select each native movie.
Require a savestate made after successful native movie playback. Do not distribute fixtures."""
from pathlib import Path
import sys,struct,zstandard
from build_a09aq import build_code,BASE
src=Path(sys.argv[1]).read_bytes();dst=Path(sys.argv[2]);dst.mkdir(parents=True,exist_ok=True)
assert src[16:23]==b'v2.0.2\0'
raw=zstandard.ZstdDecompressor().decompress(src[176:])
assert raw[:9]==b'SaveStart' and raw[64:70]==b'Memory'
def at(a):return a-0x08000000+0x60
assert struct.unpack_from('<I',raw,at(0x08bb74a0))[0]>0 and struct.unpack_from('<I',raw,at(0x08bb74cc))[0]==0
for i in range(1,8):
 for aq in (False,True):
  q=bytearray(raw)
  struct.pack_into('<I',q,at(0x08ad2fdc),0x515);struct.pack_into('<I',q,at(0x08d3d130),i)
  if aq:
   for o,b in build_code():p=at(BASE+o);q[p:p+len(b)]=b
  c=zstandard.ZstdCompressor(level=3).compress(q);h=bytearray(src[:176]);struct.pack_into('<II',h,8,len(c),len(q));(dst/f'{"AQ_" if aq else ""}POST_MOV{i:02}.ppst').write_bytes(h+c)
