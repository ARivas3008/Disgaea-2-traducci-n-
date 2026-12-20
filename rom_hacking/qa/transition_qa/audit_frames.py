"""Detect candidate one-frame bright dots from real captures, not a visual proof."""
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import label
import json
ROOT=Path(__file__).parent
def run(name):
 ps=sorted((ROOT/name/'frames').glob('frame_*.ppm'))
 def read(p):return np.asarray(Image.open(p))
 result=[];tested=0;dark=0;dark_outside=0;old=[]
 for p in ps:
  i=int(p.stem.split('_')[1]);a=read(p)
  if a.mean()<5:
   dark+=1
   w=a.min(2)>=230; w[215:,280:]=False
   # Logo original/translated text is excluded based on observed time band.
   if i>=400 and w.any():
    dark_outside+=1
  old.append((i,a,p.name))
  if len(old)>3:old.pop(0)
  if len(old)!=3 or old[2][0]-old[0][0]!=2:continue
  tested+=1
  a,b,c=(x[1] for x in old)
  m=(b.min(2)>=235)&(a.max(2)<=180)&(c.max(2)<=180)
  lab,n=label(m)
  if n:
   cnt=np.bincount(lab.ravel())
   ids=np.flatnonzero((cnt>=1)&(cnt<=12));ids=ids[ids!=0]
   if len(ids):
    mask=np.isin(lab,ids)
    yy,xx=np.where(mask)
    result.append({'frame':old[1][0],'candidate_components':len(ids),'pixels':len(xx),'first_xy':list(map(int,(xx[0],yy[0])))})
 return {'captures':len(ps),'consecutive_triplets':tested,'dark_frames':dark,'dark_frames_with_bright_pixels_outside_loading_after_logo':dark_outside,'temporal_candidates':result}
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=ROOT);args=ap.parse_args();ROOT=args.root
 out={k:run(k) for k in ['A09H','JP']}
 (ROOT/'frame_audit.json').write_text(json.dumps(out,indent=2))
 for k,v in out.items():print(k,{x:y for x,y in v.items() if x!='temporal_candidates'},'candidate frames',len(v['temporal_candidates']),v['temporal_candidates'][:15])
