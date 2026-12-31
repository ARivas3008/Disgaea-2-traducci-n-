#!/usr/bin/env python3
"""Repair MOV00 song GOPs preserving original PES packet layout and timing."""
import sys, pathlib, hashlib, json, subprocess, re, concurrent.futures
from audit_pmf import parse,getgroups
P=pathlib.Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def pts(s):return ((s[0]>>1&7)<<30)|(int.from_bytes(s[1:3],'big')>>1<<15)|(int.from_bytes(s[3:5],'big')>>1)
def split(b):return [b[i:i+2048] for i in range(0,len(b),2048)]
def stream(s,g):
 return b''.join(s[i][q+9+s[i][q+8]:q+6+int.from_bytes(s[i][q+4:q+6],'big')] for i,q in g['slots'])
def frames(s,g):
 r=stream(s,g);out=[];p=0
 for n in g['sizes']:
  out.append(r[p:p+n]);p+=n
 assert p==len(r)
 assert all(x[:5]==b'\0\0\0\1\x09' for x in out)
 return out
def segments(s,g):
 r=[];offset=0;slack={}
 for i,q in g['slots']:
  z=s[i]
  if z[q+7]&0x80:
   t=pts(z[q+9:q+14]);f,rem=divmod(t-90000,3003);assert rem==0
   r.append(f-g['frame']);slack[f-g['frame']]=sum(g['sizes'][:f-g['frame']])-offset
  offset+=int.from_bytes(z[q+4:q+6],'big')-3-z[q+8]
 assert r[0]==0 and sorted(set(r))==r and r[-1]<g['n']
 return list(zip(r,r[1:]+[g['n']])),slack
def encode(raw,g,crf):
 fs=480*272*3//2
 with open(raw,'rb') as f:f.seek(g['frame']*fs);a=f.read(g['n']*fs)
 assert len(a)==g['n']*fs
 b=subprocess.run(['ffmpeg','-nostdin','-v','error','-f','rawvideo','-pixel_format','yuv420p','-video_size','480x272','-framerate','30000/1001','-i','pipe:0','-frames:v',str(g['n']),'-an','-c:v','libx264','-threads','1','-profile:v','main','-level:v','2.1','-preset','fast','-crf',str(crf),'-x264-params','aud=1:repeat-headers=1:bframes=0:ref=1:keyint=300:min-keyint=300:scenecut=0:vbv-maxrate=1800:vbv-bufsize=1200:force-cfr=1:nal-hrd=vbr:pic-struct=1','-f','h264','pipe:1'],input=a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
 idx=[m.start() for m in re.finditer(b'\x00\x00\x00\x01\x09',b)]
 assert len(idx)==g['n'] and idx[0]==0
 return [b[s:e] for s,e in zip(idx,idx[1:]+[len(b)])]
def filler(n):
 assert n>=6
 return b'\0\0\0\1\x0c'+b'\xff'*(n-6)+b'\x80'
def fill_frames(ff,orig_sizes,seg,slack):
 out=ff.copy();pads=[0]*len(ff)
 budgets=[sum(orig_sizes[a:b]) for a,b in seg]
 used=[sum(map(len,ff[a:b])) for a,b in seg]
 # When a subtitle shifts a few bytes across a timestamp marker, allow the AU
 # to begin earlier within that very same PES, never before the marker.
 for j in range(len(seg)-1,0,-1):
  extra=budgets[j]-used[j]
  if extra<0 or 0<extra<6:
   borrow=6-extra if extra!=0 else 0
   if borrow>slack[seg[j][0]]:return None
   budgets[j]+=borrow;budgets[j-1]-=borrow
 for (a,b),budget,u in zip(seg,budgets,used):
  extra=budget-u
  if extra<0 or 0<extra<6:return None
  # Distribute filler proportional to native frame headroom, keeping native AU sizes
  # wherever possible and matching cumulative size at each original timestamp.
  for i in sorted(range(a,b),key=lambda i:orig_sizes[i]-len(ff[i]),reverse=True):
   room=max(0,orig_sizes[i]-len(ff[i]));n=min(extra,room)
   if n>=6:pads[i]+=n;extra-=n
   if extra<6:break
  if extra:
   j=max(range(a,b),key=lambda i:pads[i])
   if pads[j]==0 and extra<6:return None
   pads[j]+=extra;extra=0
  for i in range(a,b):
   if pads[i]:out[i]+=filler(pads[i])
  assert sum(map(len,out[a:b]))==budget
 return out,pads
def main():
 jp,old,raw,dest=map(pathlib.Path,sys.argv[1:5])
 src=jp.read_bytes();prev=old.read_bytes()
 assert sha(src)=='e0abe4bb6f8070268dd89eed2a86d2efd171f751db60e936b9731e6a93183752'
 assert sha(prev)=='6441a629b92a48c3d1e3929ff6dda1eb673cb290fa6ede52f2868ea8f7d81f4a'
 a,b=split(src),split(prev);ag,n=getgroups(a);bg,m=getgroups(b);assert n==m==3300
 targets=[(g,h) for g,h in zip(ag,bg) if g['frame']>=1020 and g['sizes']!=h['sizes']]
 def process(pair):
  g,h=pair;seg,slack=segments(a,g);f=frames(b,h)
  crf='A08Y';fitted=fill_frames(f,g['sizes'],seg,slack)
  if fitted is None:
   for crf in [20,22,24,26,28,30,34,38,42,46,50,54]:
    f=encode(raw,g,crf);fitted=fill_frames(f,g['sizes'],seg,slack)
    if fitted is not None:break
  if fitted is None:raise RuntimeError(('cannot preserve original PES layout',g['frame']))
  ff,pads=fitted;payload=b''.join(ff);assert len(payload)==g['orgsize'];out={};p=0
  for i,q in g['slots']:
   z=a[i];off=q+9+z[q+8];end=q+6+int.from_bytes(z[q+4:q+6],'big');n=end-off
   out[i]=z[:off]+payload[p:p+n]+z[end:];p+=n
  assert p==len(payload)
  i=g['i'];q=g['bf']+6;z=bytearray(out[i])
  for j,f in enumerate(ff):
   k=q+18+j*4;v=int.from_bytes(z[k:k+4],'big');z[k:k+4]=((v&0xff800000)|len(f)).to_bytes(4,'big')
  out[i]=bytes(z)
  info=dict(frame=g['frame'],frames=g['n'],original_pes=len(g['slots']),original_pes_anchors=seg,crf=crf,filler_bytes=sum(pads))
  print(info,flush=True)
  return out,info
 out=b.copy();reports=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for sectors,info in pool.map(process,targets):
   for i,z in sectors.items():out[i]=z
   # Reinstate original video layout in every edited group, including unused previous PES sectors.
   reports.append(info)
 # Assert native packet lengths, control fields, timestamps and audio sectors for all repaired GOPs.
 for g,h in targets:
  for i in range(g['i'],g['end']):
   z,w=a[i],out[i];assert z[:14]==w[:14]
   assert list(parse(z))==list(parse(w)),(g['frame'],i)
   for q,t,n in parse(z):
    if t==224:assert z[q:q+9+z[q+8]]==w[q:q+9+w[q+8]]
    elif t==191:
     assert z[q:q+6+18]==w[q:q+6+18]
    else:assert z[q:q+6+n]==w[q:q+6+n]
 final=b''.join(out);assert len(final)==len(src)
 gs,fc=getgroups(out);assert fc==3300 and len(gs)==len(ag)
 dest.write_bytes(final)
 (P/'repair_report.json').write_text(json.dumps(dict(sha256_original=sha(src),sha256_before=sha(prev),sha256_after=sha(final),edited_gops=reports,frames=fc,video_bytes=len(final),warning_preserved=True),indent=2))
 print('PASS',sha(final),flush=True)
if __name__=='__main__':main()

