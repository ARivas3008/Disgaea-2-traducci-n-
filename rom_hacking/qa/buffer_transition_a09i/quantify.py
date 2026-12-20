from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
def pix(p,flip=False):
 a=np.asarray(Image.open(p))
 if flip:a=a[::-1]
 m=np.any(a>35,axis=-1)
 return {'max_rgb':int(a.max()),'bright_pixels':int(m.sum()),'sha256':hashlib.sha256(a.tobytes()).hexdigest()}
def phase(name):
 d=Path(name);r=json.loads((d/'trace.json').read_text());m=[x for x in r if 'fade_quad' in x]
 st=m[0]['swap'];en=r[m[-1]['i']+1]['swap'];samples=[]
 for f in sorted((d/'frames').glob('fbo_*.ppm')):
  n=int(f.stem.split('_')[1])
  if st<=n<en:samples.append(dict(frame=n,**pix(f,True)))
 return dict(list_count=len(r),matches=len(m),index_range=[m[0]['i'],m[-1]['i']],samples=samples,bright_samples=sum(x['bright_pixels']>0 for x in samples),max_rgb_1=sum(x['max_rgb']==1 for x in samples))
def movie(name):
 d=Path(name);start=int((d/'pmf_trigger.txt').read_text());b=np.fromfile(d/'pmf_before.vram',np.uint8);v=[]
 for p in [d/'pmf_before.vram',*sorted(d.glob('pmf_after*.vram'))]:
  a=np.fromfile(p,np.uint8);v.append(dict(snapshot=p.stem,bytes=len(a),changed_bytes_vs_before=int(np.count_nonzero(a!=b)),nonzero_bytes=int(np.count_nonzero(a)),sha256=hashlib.sha256(a.tobytes()).hexdigest()))
 black=[];fbo_equal=[];small=[]
 for i in range(start+1,start+121):
  p=d/'frames'/f'frame_{i:06}.ppm'
  if not p.exists():continue
  x=pix(p)
  if x['max_rgb']<=1:
   black.append(i-start)
   f=next((d/'frames').glob(f'fbo_{i-1:06}_*.ppm'),None)
   if f:fbo_equal.append(dict(offset=i-start,match=pix(f,True)['sha256']==x['sha256'],fbo_max=pix(f,True)['max_rgb']))
  elif 0<x['bright_pixels']<100:small.append(dict(offset=i-start,**x))
 return dict(trigger=start,vram=v,black_frames_relative=black,previous_fbo= fbo_equal,bright_sparse_frames=small)
result=dict(A09H=phase('baseline'),A09I=phase('corrected'),JP_movie=movie('original2'),A09I_movie=movie('cleanboot'),fresh_boot_code_verified=Path('cleanboot/clean_code_verified.txt').read_text(),cumulative=json.loads(Path('report_i.json').read_text()))
Path('transition_results.json').write_text(json.dumps(result,indent=2))
for n in ['JP_movie','A09I_movie']:
 r=result[n];print(n,'black',r['black_frames_relative'],'sparse',r['bright_sparse_frames'],'same previous FBO',r['previous_fbo']);print('VRAM bytes changed',[(x['snapshot'],x['changed_bytes_vs_before'],x['nonzero_bytes']) for x in r['vram']])
