"""Numeric evidence from captures. Run with capture root; no ROM/save-state bytes published."""
from pathlib import Path
from PIL import Image
import numpy as np,json,sys,hashlib,struct
root=Path(sys.argv[1])
def pixels(f,flip=False):
 a=np.asarray(Image.open(f));a=a[::-1] if flip else a
 m=np.any(a>35,axis=-1)
 bb=None
 if m.any():
  y,x=np.where(m);bb=[int(v) for v in [x.min(),y.min(),x.max(),y.max()]]
 return dict(max_rgb=int(a.max()),bright_pixels=int(m.sum()),bbox=bb,rgb_sha256=hashlib.sha256(a.tobytes()).hexdigest())
def phase(d):
 r=json.loads((d/'trace.json').read_text());m=[x for x in r if 'fade_quad'in x]
 st=m[0]['swap'];en=r[m[-1]['i']+1]['swap']
 captures=[]
 for f in sorted((d/'frames').glob('fbo_*.ppm')):
  n=int(f.stem.split('_')[1])
  if st<=n<en:captures.append(dict(frame=n,**pixels(f,True)))
 return dict(fade_list_indices=[m[0]['i'],m[-1]['i']],fade_matches=len(m),depth_overrides=sum('depth_disabled_then_restored'in x for x in r),samples=captures,num_samples=len(captures),bright_samples=sum(x['bright_pixels']>0 for x in captures))
d=root/'A09H_exact2'/'frames';pairs=[]
for n in [105,108,111,112,117,118]:
 a=pixels(d/f'frame_{n:06}.ppm')
 f=next(d.glob(f'fbo_{n-1:06}_*.ppm'));b=pixels(f,True)
 pairs.append(dict(swap=n,fbo=f.name,screen=a,fbo_normalized=b,identical_rgb=a['rgb_sha256']==b['rgb_sha256']))
# Black interval in separate software pass is located between fade-out reaching RGB<=1
# and the first fade-in frame exceeding RGB 1.
d=root/'A09H_software';n=int((d/'dialogue_start.tsv').read_text().split('\t')[0]);soft=[];beg=False
for f in sorted((d/'frames').glob('frame_*.ppm')):
 i=int(f.stem.split('_')[1])
 if not n<i<=n+180:continue
 x=pixels(f)
 if x['max_rgb']<=1:beg=True
 elif beg:break
 if beg:soft.append(dict(frame=i,**x))
res=dict(exact_gl_pairs=pairs,software_dark_samples=soft,depth_experiments={n:phase(root/n) for n in ['A09H_depth_baseline','A09H_depth_test']})
print(json.dumps(res,indent=2))
