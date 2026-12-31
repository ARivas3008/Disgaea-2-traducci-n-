#!/usr/bin/env python3
"""Restore native PSP HRD/VUI and timing SEI on translated access units.
Preserves encoded picture NALs, original audio and pack layout. Private inputs only."""
from fix_dpb import *
from repair_pmf import filler,fill_frames,segments
def vui_offset(nal):
 b=Bits(rbsp(nal[1:]));profile=b.r(8);b.r(16);sid=b.ue()
 assert profile==77 and sid==0
 b.ue();poc=b.ue()
 if poc==0:b.ue()
 elif poc==1:
  b.r();b.se();b.se()
  for _ in range(b.ue()):b.se()
 b.ue();b.r();b.ue();b.ue();fm=b.r()
 if not fm:b.r()
 b.r()
 if b.r():
  for _ in range(4):b.ue()
 assert b.r()
 return b.i-1
def bits(b):return ''.join(f'{x:08b}' for x in b)
def bitbytes(s):
 s+='0'*(-len(s)%8);return bytes(int(s[i:i+8],2) for i in range(0,len(s),8))
def sps_native(j,a):
 p=bits(rbsp(a[1:]))[:vui_offset(a)]
 q=bits(rbsp(j[1:]))[vui_offset(j):].rstrip('0')
 return a[:1]+ebsp(bitbytes(p+q))
def native_au(j,a,compact=False):
 if j==a:return a
 jn=list(nal_parts(j));an=list(nal_parts(a))
 jtim=[]
 for p,n in jn:
  if n[0]&31!=6:continue
  r=rbsp(n[1:])
  for t,off,size in msg_iter(r):
   if t==0:jtim.append(p+n)
   if t==1:
    if compact:
     # All original streams are progressive (pic_struct 0); retain native
     # 8-bit CPB and 6-bit DPB values, omit optional SMPTE clock timestamp.
     b=Bits(r[off:off+size]);c=b.r(8);d=b.r(6);assert b.r(4)==0
     payload=bitbytes(f"{c:08b}{d:06b}00000"+"1")
     jtim.append(p+bytes([n[0]])+ebsp(bytes([1,len(payload)])+payload+b"\x80"))
    else:jtim.append(p+n)
 jsps=next((n for p,n in jn if n[0]&31==7),None)
 out=[];done=False
 for p,n in an:
  typ=n[0]&31
  if typ==7:
   assert jsps;out.append(p+sps_native(jsps,n))
  elif typ==6:
   ty=[t for t,_,_ in msg_iter(rbsp(n[1:]))]
   if any(t in (0,1) for t in ty):
    assert all(t in (0,1) for t in ty)
    if not done:out.extend(jtim);done=True
   elif ty==[5]:pass # encoder identification, not visual content
   else:out.append(p+n)
  elif typ==12:pass
  else:out.append(p+n)
 assert done
 r=b''.join(out)
 assert [(n[0]&31,n) for p,n in an if n[0]&31 in (1,5)]==[(n[0]&31,n) for p,n in nal_parts(r) if n[0]&31 in (1,5)]
 return r
def repair(name,jp,au):
 js,ass=split(jp),split(au);jg,jf=getgroups(js);ag,af=getgroups(ass);assert jf==af and len(jg)==len(ag)
 num=0;report=[]
 for g,h in zip(jg,ag):
  x=frames(js,g);y=frames(ass,h)
  if x==y:continue
  # Preserve the existing packet position of each timestamp, with original PTS/DTS
  # values from the parent. Keep original AU sizes wherever the padding budget permits.
  # Existing A09AU anchor locations may be slightly shifted from JP.
  seg,slack=segments(ass,h)
  z=[native_au(i,k) for i,k in zip(x,y)]
  fitted=fill_frames(z,h['sizes'],seg,slack)
  if fitted is None:
   z=[native_au(i,k,True) for i,k in zip(x,y)]
   fitted=fill_frames(z,h['sizes'],seg,slack)
  if fitted is None:
   # Rebudget at GOP level only; rewrite timestamp values based on actual AU start
   # below if required. For now reject instead of moving a timestamp.
   raise RuntimeError((name,g['frame'],'timing SEI exceeds segment budget'))
  z,pads=fitted;payload=b''.join(z);assert len(payload)==h['orgsize']
  pos=0
  for i,q in h['slots']:
   s=ass[i];a=q+9+s[q+8];b=q+6+int.from_bytes(s[q+4:q+6],'big');n=b-a
   ass[i]=s[:a]+payload[pos:pos+n]+s[b:];pos+=n
  assert pos==len(payload)
  i=h['i'];q=h['bf']+6;s=bytearray(ass[i])
  for k,v in enumerate(z):
   p=q+18+k*4;w=int.from_bytes(s[p:p+4],'big');s[p:p+4]=((w&0xff800000)|len(v)).to_bytes(4,'big')
  ass[i]=bytes(s);num+=len(z)
  jc=ac=None
  for k,(u,v) in enumerate(zip(x,z)):
   _,jc,jt=extract_timing(u,jc);_,ac,at=extract_timing(v,ac);assert jt==at,(name,g['frame'],k,jt,at)
  report.append({'frame':g['frame'],'frames':len(z),'padding':sum(pads)})
  if len(report)%20==0:print(name,len(report),g['frame'],flush=True)
 result=b''.join(ass);assert len(result)==len(au)
 return result,{'frames':af,'adjusted_frames':num,'adjusted_groups':len(report),'sha256':hashlib.sha256(result).hexdigest(),'groups':report}
def main():
 src=W/'JP.iso';parent=W/'A09AU.iso';dest=W/'A09AX.iso';shutil.copyfile(parent,dest)
 report={}
 with src.open('rb') as f,parent.open('rb') as g,dest.open('r+b') as k,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as j,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(k.fileno(),0) as d:
  js,ass=iso_files(j),iso_files(a)
  for name in sorted(x for x in js if x.endswith('.PMF') and 'MOV00' not in x and 'ICON1' not in x):
   if len(sys.argv)>1 and not any(i in name for i in sys.argv[1:]):continue
   p,n=js[name];q,m=ass[name];assert n==m;data,qa=repair(name,j[p:p+n],a[q:q+m]);d[q:q+m]=data;report[name]=qa
   (P/'A09AX_timing_report.json').write_text(json.dumps(report,indent=2)+'\n');print(name,qa['frames'],qa['adjusted_groups'],flush=True)
  print('ISO sha256',hashlib.sha256(d).hexdigest())
if __name__=='__main__':main()
