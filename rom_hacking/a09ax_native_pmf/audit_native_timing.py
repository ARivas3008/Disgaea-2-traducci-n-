#!/usr/bin/env python3
"""Verify all frame payloads, timing, original non-video bytes, and decoded pictures."""
from fix_dpb import *
import subprocess,concurrent.futures
from repair_pmf import stream
def ffhash(s,g):
 data=b''.join(stream(s,h) for h in g)
 p=subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-f','h264','-i','pipe:0','-map','0:v:0','-pix_fmt','yuv420p','-f','framemd5','pipe:1'],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 assert p.returncode==0 and not p.stderr,p.stderr[:1000]
 lines=[l.rsplit(b',',1)[-1].strip() for l in p.stdout.splitlines() if l and l[:1]!=b'#']
 return len(lines),hashlib.sha256(b'\n'.join(lines)).hexdigest()
def verify(name,j,a,b):
 js,ass,bs=map(split,(j,a,b));jg,n=getgroups(js);ag,m=getgroups(ass);bg,l=getgroups(bs);assert n==m==l
 audio=0;changed=0
 for i,(x,y,z) in enumerate(zip(js,ass,bs)):
  if y==z:continue
  changed+=1;assert i!=0 and y[:14]==z[:14];assert list(parse(y))==list(parse(z))
  for q,t,k in parse(y):
   if t==224:assert y[q:q+9+y[q+8]]==z[q:q+9+z[q+8]]
   elif t==191:assert y[q:q+24]==z[q:q+24]
   else:assert y[q:q+6+k]==z[q:q+6+k]
 for y,z in zip(ass[1:],bs[1:]):
  if any(t==189 for q,t,k in parse(y)):assert y==z;audio+=1
 for h,i,k in zip(jg,ag,bg):
  assert (h['frame'],h['n'],h['i'],h['end'])==(i['frame'],i['n'],i['i'],i['end'])==(k['frame'],k['n'],k['i'],k['end'])
  jc=bc=None
  for x,y,z in zip(frames(js,h),frames(ass,i),frames(bs,k)):
   _,jc,jt=extract_timing(x,jc);_,bc,bt=extract_timing(z,bc);assert jt==bt
   assert [(v[0]&31,v) for p,v in nal_parts(y) if v[0]&31 in (1,5)]==[(v[0]&31,v) for p,v in nal_parts(z) if v[0]&31 in (1,5)]
 x=ffhash(ass,ag);y=ffhash(bs,bg);assert x==y and x[0]==n,(name,x,y,n)
 r=dict(frames=n,gops=len(bg),changed_sectors=changed,audio_sectors_unchanged=audio,native_timing_all=True,all_picture_nals_unchanged=True,decoded_pixel_hash=x[1],decoded_pixels_equal=True)
 print(name,r,flush=True);return name,r
def main():
 report={}
 with (W/'JP.iso').open('rb') as f,(W/'A09AU.iso').open('rb') as g,(W/'A09AX.iso').open('rb') as k,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as j,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(k.fileno(),0,access=mmap.ACCESS_READ) as b:
  js,ass,bs=map(iso_files,(j,a,b));assert ass==bs and len(a)==len(b)
  names=sorted(x for x in js if 'MOV' in x and x.endswith('.PMF') and 'MOV00' not in x)
  pos=0
  for u,n in sorted(ass[x] for x in names):
   assert a[pos:u]==b[pos:u];pos=u+n
  assert a[pos:]==b[pos:]
  with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
   futures=[pool.submit(verify,x,j[js[x][0]:sum(js[x])],a[ass[x][0]:sum(ass[x])],b[bs[x][0]:sum(bs[x])]) for x in names]
   for f in concurrent.futures.as_completed(futures):
    x,r=f.result();report[x]=r;(P/'A09AX_static_QA.json').write_text(json.dumps({'non_advertisement_iso_bytes_identical':True,'movies':report},indent=2)+'\n')
if __name__=='__main__':main()
