"""Compare host GL color-buffer clears and PSP debugger samples around movie skip.
Captures are local, result JSON contains metrics only."""
import argparse,collections,hashlib,json,re
from pathlib import Path
import numpy as np
from PIL import Image
def audit(dir):
 log=Path(str(dir)+'_capture.log').read_text()
 match=re.search(r'start sent at (\d+)',log)
 signal=int(match[1]) if match else None
 clears=collections.defaultdict(list);swaps={}
 for line in (dir/'gl.tsv').read_text().splitlines():
  try:f,k,m,b,c,d=line.split();f,b,c,d=int(f),int(b),int(c),int(d)
  except ValueError:continue
  if k=='clear' and int(m,16)&0x4000:clears[f+1].append(b)
  if k=='swap':swaps[f]=(c,d)
 images=[]
 for p in sorted(dir.glob('*gpu.buffer.renderColor.bin')):
  try:
   in_img=Image.open(p);a=np.asarray(in_img.convert('RGB'))
   bright=(a.min(2)>=230);colored=(a.max(2)-a.min(2)>25)&(a.max(2)>35)
   nonblack=a.max(2)>10;yy,xx=np.where(nonblack)
   images.append({'sample':p.name,'size':list(in_img.size),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'nonblack':int(nonblack.sum()),'bright':int(bright.sum()),'colored':int(colored.sum()),'nonblack_bounds':list(map(int,[xx.min(),yy.min(),xx.max(),yy.max()])) if len(xx) else None})
  except Exception as e:images.append({'sample':p.name,'error':repr(e)})
 vr=[]
 for p in sorted(dir.glob('*memory.read.bin')):
  b=p.read_bytes();vr.append({'sample':p.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'zero_bytes':b.count(b'\0')})
 frames=[]
 if signal is not None:
  for f in sorted(swaps):
   if signal-4<=f<=signal+100:
    frames.append({'swap':f,'color_clear_fbos':clears[f],'draws_since_last_swap':swaps[f][1]-swaps.get(f-1,(0,0))[1]})
 displayed=[]
 for p in sorted((dir/'frames').glob('frame_*.ppm')):
  n=int(p.stem.split('_')[1])
  if signal is None or not signal-5<=n<=signal+95:continue
  a=np.asarray(Image.open(p));c=(a.max(2)-a.min(2)>25)&(a.max(2)>35);w=a.min(2)>=230
  displayed.append({'frame':n,'nonblack':int((a.max(2)>10).sum()),'colored':int(c.sum()),'bright':int(w.sum())})
 fbo_pairs=[]
 for p in sorted((dir/'frames').glob('fbo_*.ppm')):
  n=int(p.stem.split('_')[1]);nxt=dir/'frames'/f'frame_{n+1:06}.ppm';cur=dir/'frames'/f'frame_{n:06}.ppm'
  if not nxt.exists() or not cur.exists():continue
  a=np.asarray(Image.open(p))[::-1];b=np.asarray(Image.open(cur));c=np.asarray(Image.open(nxt))
  fbo_pairs.append({'swap':n,'fbo':int(p.stem.split('_')[2]),'same_display':bool(np.array_equal(a,b)),'next_display':bool(np.array_equal(a,c)),'fbo_rgb_nonzero':int(np.any(a!=0,axis=2).sum()),'display_rgb_nonzero':int(np.any(b!=0,axis=2).sum()),'fbo_nonblack':int((a.max(2)>10).sum()),'display_nonblack':int((b.max(2)>10).sum())})
 fbo_metrics={'paired':len(fbo_pairs),'matches_next':sum(x['next_display'] for x in fbo_pairs),'matches_same_or_next':sum(x['same_display'] or x['next_display'] for x in fbo_pairs),'both_exact_black':[x['swap'] for x in fbo_pairs if x['fbo_rgb_nonzero']==x['display_rgb_nonzero']==0],'other_pairs':[x for x in fbo_pairs if not x['next_display']]}
 return {'fbo_metrics':fbo_metrics,'skip_signal_at_swap':signal,'total_swaps':len(swaps),'observed_color_clears':sum(map(len,clears.values())),'frame_window':frames,'render_color_samples':images,'VRAM_samples':vr,'display_samples':displayed}
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('dirs',nargs='+',type=Path);a.add_argument('-o',type=Path,required=True);args=a.parse_args()
 j={p.name:audit(p) for p in args.dirs};args.o.write_text(json.dumps(j,indent=2))
 for k,v in j.items():
  print(k,'skip',v['skip_signal_at_swap'],'swaps',v['total_swaps'],'clears',v['observed_color_clears'])
  print('fbo',v['fbo_metrics']);print('render',v['render_color_samples']);print('VRAM',[(x['sample'],x['bytes'],x['zero_bytes']) for x in v['VRAM_samples']])
  for c in ['frame_window','display_samples']:
   print(c,len(v[c]),v[c][:5])
