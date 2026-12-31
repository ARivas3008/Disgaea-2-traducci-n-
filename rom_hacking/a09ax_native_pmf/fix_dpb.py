#!/usr/bin/env python3
"""Preserve native one-picture output cadence in the existing translated H.264 AUs.
Modify only pic_timing SEI in the user's supplied ISO; retain AU size, all slices and PMF layout."""
from pathlib import Path
import sys, hashlib, collections, mmap, json, re, shutil
P=Path(__file__).resolve().parent;W=P.parent
sys.path[:0]=[str(P/'prior'),str(W)]
from audit_pmf import parse,getgroups
from repair_pmf import split,frames
from iso9660 import iso_files
class Bits:
 def __init__(self,b):self.b=b;self.i=0
 def r(self,n=1):
  assert self.i+n<=len(self.b)*8
  v=0
  for i in range(self.i,self.i+n):v=(v<<1)|((self.b[i//8]>>(7-i%8))&1)
  self.i+=n;return v
 def ue(self):
  n=0
  while not self.r():n+=1;assert n<=31
  return (1<<n)-1+self.r(n)
 def se(self):
  x=self.ue();return (x+1)//2 if x&1 else -(x//2)
def rbsp(b):return b.replace(b'\0\0\3',b'\0\0')
def ebsp(b):
 o=bytearray();z=0
 for x in b:
  if z>=2 and x<=3:o.append(3);z=0
  o.append(x);z=z+1 if x==0 else 0
 return bytes(o)
def hrd(b):
 c=b.ue()+1;b.r(8)
 for _ in range(c):b.ue();b.ue();b.r()
 initial=b.r(5)+1;cpb=b.r(5)+1;dpb=b.r(5)+1;b.r(5)
 return (initial,cpb,dpb)
def sps(nal):
 b=Bits(rbsp(nal[1:]));profile=b.r(8);b.r(16);sid=b.ue()
 if profile in (100,110,122,244,44,83,86,118,128,138,139,134,135):
  chroma=b.ue()
  if chroma==3:b.r()
  b.ue();b.ue();b.r()
  if b.r():
   for k in range(8 if chroma!=3 else 12):
    if b.r():
     last=next_=8
     for _ in range(16 if k<6 else 64):
      if next_:next_=(last+b.se()+256)%256
      last=next_ or last
 b.ue();poc=b.ue()
 if poc==0:b.ue()
 elif poc==1:
  b.r();b.se();b.se()
  for _ in range(b.ue()):b.se()
 refs=b.ue();b.r();b.ue();b.ue();fm=b.r()
 if not fm:b.r()
 b.r()
 if b.r():
  for _ in range(4):b.ue()
 assert b.r(),'no VUI'
 if b.r():
  if b.r(8)==255:b.r(32)
 if b.r():b.r()
 if b.r():
  b.r(4)
  if b.r():b.r(24)
 if b.r():b.ue();b.ue()
 if b.r():b.r(32);b.r(32);b.r()
 a=hrd(b) if b.r() else None
 c=hrd(b) if b.r() else None
 if a or c:b.r()
 pic=b.r()
 return (sid,refs,a or c,pic)
START=re.compile(rb'\x00\x00\x00?\x01')
def nal_parts(au):
 ms=list(START.finditer(au));assert ms and ms[0].start()==0
 for j,m in enumerate(ms):
  e=ms[j+1].start() if j+1<len(ms) else len(au)
  yield au[m.start():m.end()],au[m.end():e]
def msg_iter(b):
 p=0
 while p<len(b):
  if b[p:]==b'\x80' or not any(b[p:]):break
  typ=0
  while b[p]==255:typ+=255;p+=1
  typ+=b[p];p+=1;n=0
  while b[p]==255:n+=255;p+=1
  n+=b[p];p+=1;assert p+n<=len(b)
  yield typ,p,n;p+=n
def extract_timing(au,config,desired=None):
 out=[];seen=[];cfg=config
 for pre,nal in nal_parts(au):
  typ=nal[0]&31
  if typ==7:cfg=sps(nal)
  if typ!=6:out.append(pre+nal);continue
  r=bytearray(rbsp(nal[1:]));changed=False
  for t,p,n in msg_iter(r):
   if t!=1:continue
   assert cfg and cfg[2],('missing timing',cfg)
   _,cpb,dpb=cfg[2];b=Bits(r[p:p+n]);c=b.r(cpb);d=b.r(dpb)
   seen.append((c,d,cpb,dpb))
   if desired is not None and d!=desired:
    assert desired<1<<dpb
    for k in range(dpb):
     a=p*8+cpb+k;mask=1<<(7-a%8);r[a//8]=(r[a//8]&~mask)|((desired>>(dpb-1-k)&1)*mask)
    changed=True
  if changed:
   v=bytes([nal[0]])+ebsp(r)
   # No slice or AU layout changes. Annex B trailing_zero_8bits are admissible; never grow.
   assert len(v)<=len(nal),(len(v),len(nal),seen)
   v+=b'\0'*(len(nal)-len(v))
   out.append(pre+v)
  else:out.append(pre+nal)
 assert len(seen)==1,(len(seen),cfg)
 z=b''.join(out);assert len(z)==len(au)
 return z,cfg,seen[0]
def fix_file(name,jp,au):
 js,ass=split(jp),split(au);jg,jf=getgroups(js);ag,af=getgroups(ass)
 assert jf==af and len(jg)==len(ag)
 counts=collections.Counter();cfgs=collections.Counter();trans=[];diff=[];prev=None;changes=[]
 for g,h in zip(jg,ag):
  assert (g['frame'],g['n'],g['i'],g['end'])==(h['frame'],h['n'],h['i'],h['end'])
  jx=frames(js,g);ax=frames(ass,h);out=[];jc=ac=None;num=0
  for k,(x,y) in enumerate(zip(jx,ax)):
   _,jc,jt=extract_timing(x,jc);z,ac,at=extract_timing(y,ac,jt[1]);out.append(z)
   counts[(jt[1],at[1])]+=1;cfgs[(jc[2],ac[2])]+=1
   # the CPB step itself remains unchanged.
   nt=extract_timing(z,ac)[2];assert nt==(at[0],jt[1],at[2],at[3])
   if prev is not None and prev!=at[1]:trans.append([g['frame']+k,prev,at[1]])
   prev=at[1]
   if z!=y:num+=1
  if num:
   payload=b''.join(out);assert len(payload)==h['orgsize'];pos=0
   for i,q in h['slots']:
    s=ass[i];a=q+9+s[q+8];b=q+6+int.from_bytes(s[q+4:q+6],'big');n=b-a
    z=s[:a]+payload[pos:pos+n]+s[b:];pos+=n
    if z!=s:ass[i]=z;changes.append(i)
   assert pos==len(payload);diff.append([g['frame'],num])
 data=b''.join(ass);assert len(data)==len(au)
 qa={'frames':af,'delay_pairs':{str(k):v for k,v in counts.items()},'hrd_pairs':{str(k):v for k,v in cfgs.items()},'old_transitions':trans,'groups_adjusted':len(diff),'frames_adjusted':sum(x[1] for x in diff),'sectors_adjusted':len(set(changes)),'target_sha256':hashlib.sha256(data).hexdigest()}
 print(name,qa['frames'],qa['delay_pairs'],qa['frames_adjusted'],qa['groups_adjusted'],flush=True)
 return data,qa
def main():
 parent=W/'A09AU.iso';source=W/'JP.iso';dest=W/'A09AW.iso';shutil.copyfile(parent,dest)
 report={}
 with source.open('rb') as f,parent.open('rb') as g,dest.open('r+b') as k,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as j,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(k.fileno(),0) as d:
  js,ass=iso_files(j),iso_files(a)
  for name in sorted(x for x in js if x.endswith('.PMF')):
   p,n=js[name];q,m=ass[name];assert n==m
   data,qa=fix_file(name,j[p:p+n],a[q:q+m]);d[q:q+m]=data;report[name]=qa
   (P/'A09AW_timing_report.json').write_text(json.dumps(report,indent=2)+'\n')
  print('ISO sha256',hashlib.sha256(d).hexdigest())
if __name__=='__main__':main()
