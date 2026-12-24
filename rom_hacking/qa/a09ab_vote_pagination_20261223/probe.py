import bisect,struct,mmap,glob,hashlib,zipfile,re,sys,collections,string
from vcdiff import spans
from pathlib import Path
class Virtual:
 def __init__(self,delta,source):
  self.d=delta;self.s=source;self.sp=list(spans(delta));self.starts=[p for p,*_ in self.sp];self.size=self.sp[-1][0]+self.sp[-1][1]
 def read(self,a,n):
  assert 0<=a<=a+n<=self.size
  out=bytearray();i=bisect.bisect_right(self.starts,a)-1
  while n:
   p,k,d,s=self.sp[i];q=a-p;z=min(n,k-q);assert z>0
   out.extend(self.d[d+q:d+q+z] if s is None else self.s[s+q:s+q+z]);a+=z;n-=z;i+=1
  return bytes(out)
 def tree(self):
  read=self.read;desc=read(16*2048,2048);assert desc[1:6]==b'CD001';out={}
  def ext(b):return struct.unpack_from('<I',b,2)[0]*2048,struct.unpack_from('<I',b,10)[0]
  def walk(o,n,path):
   b=read(o,n);i=0
   while i<n:
    ln=b[i]
    if not ln:i=(i//2048+1)*2048;continue
    x=b[i:i+ln];i+=ln;a,z=ext(x);k=x[33:33+x[32]]
    if k in (b'\0',b'\1'):continue
    name=path+'/'+k.decode().split(';')[0]
    if x[25]&2:walk(a,z,name)
    else:out[name]=(a,z)
  walk(*ext(desc[156:190]),'');return out


