"""QA: compare RGB capture measurements, FBO samples and ISO reads, not assets.
Usage: python verify_transition.py ROOT ORIGINAL_ISO PATCHED_ISO
ROOT contains A09H_stage, JP_stage, captured by hook_fbo.c.
"""
from pathlib import Path
from PIL import Image
import numpy as np, json, sys, mmap, hashlib, struct
root=Path(sys.argv[1]); original=Path(sys.argv[2]); patched=Path(sys.argv[3])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def extents(mm):
 def record(o):
  x=mm[o:o+mm[o]]
  return struct.unpack_from('<I',x,2)[0]*2048,struct.unpack_from('<I',x,10)[0],x[25],x[33:33+x[32]].decode('ascii').split(';')[0]
 def walk(o,s,prefix):
  i=o
  while i<o+s:
   if not mm[i]:i=(i//2048+1)*2048;continue
   a,b,flag,key=record(i);i+=mm[i]
   if key in ('\0','\1'):continue
   name=prefix+'/'+key
   if flag&2:yield from walk(a,b,name)
   else:yield name,a,b
 o,s,*_=record(16*2048+156)
 return list(walk(o,s,''))
def pixels(p):
 a=np.asarray(Image.open(p))
 return dict(max_rgb=int(a.max()),nonzero_pixels=int(np.any(a!=0,axis=-1).sum()),rgb_sha256=hashlib.sha256(a.tobytes()).hexdigest())
def readrows(d,start,end):
 for l in (d/'io.tsv').read_text().splitlines():
  f,m,o,n,r=l.split('\t');f,o,n,r=map(int,(f,o,n,r))
  if start<=f<=end:yield [f-start,m,o,n,r]
def scan(d,marker):
 start=int((d/(marker+'_start.tsv')).read_text().split('\t')[0])
 frames=[]
 for f in sorted((d/'frames').glob('frame_*.ppm')):
  n=int(f.stem.split('_')[1])
  if start<n<=start+180:
   e=dict(frame=n,relative=n-start,display=pixels(f),fbo=[dict(file=x.name,**pixels(x)) for x in sorted((d/'frames').glob(f'fbo_{n:06}_*.ppm'))])
   frames.append(e)
 return dict(start=start,captured_count=len(frames),black=[x for x in frames if x['display']['max_rgb']==0],rows=frames,reads=list(readrows(d,start,start+180)))
result=dict(original_sha256=sha(original),patched_sha256=sha(patched),experiments={})
with original.open('rb') as x,patched.open('rb') as y,mmap.mmap(x.fileno(),0,access=mmap.ACCESS_READ) as xm,mmap.mmap(y.fileno(),0,access=mmap.ACCESS_READ) as ym:
 ex=extents(ym)
 for stage in ['stage','quit']:
  both={v:scan(root/(v+'_stage'),stage) for v in ['A09H','JP']}
  a,b=both['A09H'],both['JP']
  aa={v['relative']:v for v in a['rows']};bb={v['relative']:v for v in b['rows']}
  rows=[]
  for rr in a['reads']:
   f,m,o,n,r=rr
   name=next((name for name,off,size in ex if off<=o<off+size),None)
   rows.append(dict(relative=f,method=m,offset=o,requested=n,actual=r,file=name,identical_iso_bytes=xm[o:o+n]==ym[o:o+n]))
  result['experiments'][stage]=dict(
      variants={v:{k:a for k,a in r.items() if k not in ['rows','reads']} for v,r in both.items()},
      identical_read_sequence=a['reads']==b['reads'],patched_reads=rows,
      frames_same_rgb_relative=[i for i in sorted(aa.keys()&bb.keys()) if aa[i]['display']['rgb_sha256']==bb[i]['display']['rgb_sha256']],
      near_black_frames={v:[r for r in info['rows'] if r['display']['max_rgb']<=15] for v,info in both.items()})
print(json.dumps(result,indent=2))
