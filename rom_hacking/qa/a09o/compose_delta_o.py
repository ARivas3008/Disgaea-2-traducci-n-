#!/usr/bin/env python3
"""Cumulative VCDIFF from original JP ISO; reuse verified previous patch spans."""
import sys, mmap, hashlib, pathlib, json
sys.path.insert(0,'../a09e')
from vcdiff import V,spans
P=pathlib.Path
MAGIC=bytes.fromhex('d6c3c40000');W=4*1024*1024
def addop(ops,p,n,s=None):
 if not n:return
 if ops:
  x,k,r=ops[-1]
  if x+k==p and ((r is None and s is None) or (r is not None and s==r+k)):
   ops[-1]=(x,k+n,r);return
 ops.append((p,n,s))
def window(target,ops):
 copies=[(s,s+n) for p,n,s in ops if s is not None];source=min((s for s,e in copies),default=0);end=max((e for s,e in copies),default=0)
 data=bytearray();inst=bytearray();addr=bytearray()
 for p,n,s in ops:
  if s is None:inst+=b'\x01'+V(n);data+=target[p:p+n]
  else:inst+=b'\x13'+V(n);addr+=V(s-source)
 body=V(sum(n for p,n,s in ops))+b'\0'+V(len(data))+V(len(inst))+V(len(addr))+data+inst+addr
 return (b'\x01'+V(end-source)+V(source) if copies else b'\x00')+V(len(body))+body
def encode_windows(target,ops,path):
 ops=iter(ops);p,n,s=next(ops,(0,0,None));off=0
 with open(path,'wb') as f:
  f.write(MAGIC)
  while off<len(target):
   end=min(off+W,len(target));win=[]
   while off<end:
    assert p==off and n>0,(p,off,n)
    q=min(n,end-off);addop(win,off,q,s);off+=q
    p+=q;n-=q
    if s is not None:s+=q
    if not n:p,n,s=next(ops,(off,0,None))
   f.write(window(target,win))
 assert not n
def verify(source,target,patch):
 f=P(patch).read_bytes();h=hashlib.sha256();q=0
 for p,n,d,s in spans(f):
  assert p==q
  b=f[d:d+n] if s is None else source[s:s+n];assert b==target[p:p+n],p
  h.update(b);q+=n
 assert q==len(target) and h.hexdigest()==hashlib.sha256(target).hexdigest()
 return dict(bytes=len(f),sha256=hashlib.sha256(f).hexdigest(),target_sha256=h.hexdigest(),target_bytes=q)
def iso_ops(source,target,prior_delta):
 p=0
 for p0,n,d,s in spans(prior_delta):
  assert p0==p
  if s is None:yield(p,n,None)
  elif source[s:s+n]==target[p:p+n]:yield(p,n,s)
  else:
   for k in range(0,n,2048):
    z=min(2048,n-k);yield(p+k,z,s+k if source[s+k:s+k+z]==target[p+k:p+k+z] else None)
  p+=n
 if p<len(target):yield(p,len(target)-p,None)
def binary_ops(src,dst):
 # fixed block dictionary with sliding destination lookup; COPY only on exact equality
 B=32;index={src[i:i+B]:i for i in range(0,len(src)-B+1,B)}
 pos=0;pending=0
 while pos+B<=len(dst):
  j=index.get(dst[pos:pos+B])
  if j is None:pos+=1;continue
  if pos>pending:yield(pending,pos-pending,None)
  n=B
  while pos+n+256<=len(dst) and j+n+256<=len(src) and src[j+n:j+n+256]==dst[pos+n:pos+n+256]:n+=256
  while pos+n<len(dst) and j+n<len(src) and src[j+n]==dst[pos+n]:n+=1
  yield(pos,n,j);pos+=n;pending=pos
 if pending<len(dst):yield(pending,len(dst)-pending,None)
def main():
 out=P('/mnt/data');out.mkdir(parents=True,exist_ok=True)
 path=out/'Disgaea2_RC13D_P21_A09O_FULL_ISO_Experimental.xdelta'
 with open('../JP.iso','rb') as sf,open('A09O.iso','rb') as tf,mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as t:
  old=next(P('inputs').glob('*A09N*.xdelta')).read_bytes()
  encode_windows(t,iso_ops(s,t,old),path)
  rep=verify(s,t,path);rep['source_sha256']=hashlib.sha256(s).hexdigest()
  P('QA_DELTA.json').write_text(json.dumps(rep,indent=2));print('PASS ISO xdelta',rep,flush=True)
if __name__=='__main__':main()





