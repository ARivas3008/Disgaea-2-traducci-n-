"""Apply four specific script-command translations; preserve native lengths and DLC member extents."""
from probe import *
from hashlib import sha256
import json
from native_b import lzs_replay
from make_recovery_v import build as make_delta
import subprocess,tempfile
P=Path(__file__).resolve().parent
def exact_encode(blob,target):
 new=lzs_replay(blob,target)
 if len(new)>len(blob):
  with tempfile.TemporaryDirectory() as td:
   a,b,c=[Path(td)/n for n in ['raw','replay','exact']];a.write_bytes(target);b.write_bytes(new)
   subprocess.run([str(P/'exact_lzs'),str(a),str(b),str(c),str(len(blob))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);new=c.read_bytes()
 elif len(new)<len(blob):
  need=len(blob)-len(new);mark=new[12];res=bytearray(new[:16]);i=16;pos=0
  while i<len(new):
   l=i;c=new[i];i+=1;n=1
   if c==mark:
    d=new[i];i+=1
    if d!=mark:n=new[i];i+=1
   if need and n>3:
    lit=bytes([x for k in target[pos:pos+n] for x in ([k,k] if k==mark else [k])]);gap=len(lit)-(i-l)
    if 0<gap<=need:res.extend(lit);need-=gap
    else:res.extend(new[l:i])
   else:res.extend(new[l:i])
   pos+=n
  assert not need;struct.pack_into('<I',res,8,len(res)-4);new=bytes(res)
 assert len(new)==len(blob) and dec(new)==target
 return new
