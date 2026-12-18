"""Native TV presenter plates, common glyph metrics, preserve palette and storage flags."""
import sys,json,mmap
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
import geography as g
P=Path(__file__).resolve().parent
NAMES={23:'Usagi',38:'Usagi',394:'Axel',476:None,510:'Axel'}
FONT=g.FONT;SIZE=17;SCALE=.9
def paint(q,pal,t,x0,x1,y0,y1,sample):
 # Each row retains its own white native plate color.
 sub=q[y0:y1,x0:x1];colors=pal[sub]
 ink=(colors[:,:,3]>200)
 bg=q[y0:y1,sample].copy()
 assert np.all(pal[bg,:3].mean(1)>230)
 sub[ink]=np.broadcast_to(bg[:,None],sub.shape)[ink]
 font=ImageFont.truetype(FONT,SIZE*4)
 b=font.getbbox(t);im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8))
 ImageDraw.Draw(im).text((4-b[0],4-b[1]),t,font=font,fill=255)
 im=im.resize((round(im.width/4*SCALE),round(im.height/4)),Image.Resampling.LANCZOS)
 ma=np.asarray(im).astype(float)/255;hh,ww=ma.shape
 assert ww<x1-x0-2 and hh<=y1-y0
 x=(x0+x1-ww)//2;y=(y0+y1-hh)//2
 base=q[y:y+hh,x:x+ww];rgba=pal[base].astype(float)/255
 mask=ma>.03
 assert np.all(rgba[mask,3]>.99) and np.all(rgba[mask,:3].mean(1)>.85)
 dark=np.array([.30,.30,.27,1.])
 rgba=rgba*(1-ma[:,:,None])+dark*ma[:,:,None]
 choices=pal.astype(float)/255
 idx=((rgba[:,:,None,:]-choices[None,None,:,:])**2*np.array([1,1,1,2])).sum(-1).argmin(-1).astype(np.uint8)
 base[mask]=idx[mask]
 return [x,y,ww,hh]
def main(iso):
 a=json.loads((P/'anm_info.json').read_text());reports=[]
 with open(iso,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  for d in a:
   id=d['id']
   if id not in NAMES:continue
   w,h,b=d['w'],d['h'],d['nb'];o=d['plane_offset'];p=d['pal_offsets'][1]
   pal=np.frombuffer(m[p:p+1024],np.uint8).reshape(256,4);raw=m[o:o+w*h*b//8]
   swizzled=bool(d['tex'][d['texture']][-1]);assert b==8
   old=g.unsw(raw,w,h,b) if swizzled else np.frombuffer(raw,np.uint8).reshape(h,w).copy()
   q=old.copy();ed=[]
   if NAMES[id]:
    y1=27 if NAMES[id]=='Axel' else 28
    ed.append(dict(text=NAMES[id],bbox=paint(q,pal,NAMES[id],52,132,9,y1,46)))
   # right plate is rendered from two UVs. Rejoin into logical plate then write both pieces.
   top=np.concatenate([q[:58,:512],q[69:127,:128]],axis=1)
   y1=27 if id in (394,510) else 28
   ed.append(dict(text='Pleinair',bbox=paint(top,pal,'Pleinair',505,598 if id in (394,510) else 602,10,y1,599 if id in (394,510) else 602)))
   q[:58,:512]=top[:,:512];q[69:127,:128]=top[:,512:]
   if w==640:
    # Also localize the full-width duplicate right plate in its own original geometry.
    ed.append(dict(text='Pleinair',bbox=paint(q,pal,'Pleinair',505,598 if id==510 else 602,10,y1,599 if id==510 else 602)))
   new=g.sw(q,b) if swizzled else q.tobytes()
   assert len(new)==len(raw)
   allowed=np.zeros(q.shape,bool);allowed[9:28,52:132]=1;allowed[10:28,505:min(w,602)]=1;allowed[79:97,:90]=1
   assert np.array_equal(old[~allowed],q[~allowed]),id
   (P/f'presenter_{o}.bin').write_bytes(new);Image.fromarray(pal[q]).save(P/f'presenter{id}_final.png')
   reports.append(dict(id=id,offset=o,duplicates=[o],before=g.sha(raw),after=g.sha(new),palette=g.sha(pal.tobytes()),swizzled=swizzled,edits=ed,native_uv=d['rect']))
 (P/'presenters_report.json').write_text(json.dumps(dict(font=Path(FONT).name,size=SIZE,horizontal_scale=SCALE,atlases=reports),indent=2))
if __name__=='__main__':main(sys.argv[1])
