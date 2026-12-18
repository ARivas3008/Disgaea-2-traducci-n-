#!/usr/bin/env python3
"""Native-index edits for known map caption UVs; consistent glyph mask across layouts."""
import hashlib,struct,mmap,sys,json
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import numpy as np
P=Path(__file__).resolve().parent
FONT='/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf'
SIZE=22; SCALE_X=.74; S=4
NAMES=['Aldea de Holt','Gran río Daros','Gran caverna demoníaca','Coliseo','Sala de reuniones del coliseo','Altar subterráneo del coliseo','Ciudad de Alche','Torre de la Espiral Divina','Camino al castillo de Zenon','Puerta del castillo de Zenon','Castillo de Zenon','Castillo misterioso']
def sha(b):return hashlib.sha256(b).hexdigest()
def masks(t):
 f=ImageFont.truetype(FONT,SIZE*S)
 x0,y0,x1,y1=f.getbbox(t,stroke_width=2*S);w=x1-x0+4*S;h=y1-y0+4*S
 masks=[]
 for radius in [2,1,0]:
  z=Image.new('L',(w,h));d=ImageDraw.Draw(z);d.text((2*S-x0,2*S-y0),t,font=f,fill=255,stroke_width=radius*S,stroke_fill=255)
  z=z.resize((round(w/S*SCALE_X),round(h/S)),Image.Resampling.LANCZOS);masks.append(np.asarray(z)/255.)
 box=np.argwhere(masks[0]>0.03);y0,x0=box.min(0);y1,x1=box.max(0)+1
 return [m[y0:y1,x0:x1] for m in masks]
def paint(t,w,h,pal,allowed,colors):
 ma=masks(t);hh,ww=ma[0].shape
 assert ww<=w-4 and hh<=h-2,(t,ww,hh,w,h)
 rgba=np.zeros((hh,ww,4),float)
 # Use the same mask/metrics and layer construction for every geographic name.
 # Local tint comes from the existing texture palette, never from a replacement palette.
 for m,c in zip(ma,colors):
  alpha=m
  rgba[:,:,:3]=np.asarray(c)[None,None,:]*alpha[:,:,None]+rgba[:,:,:3]*(1-alpha[:,:,None])
  rgba[:,:,3]=alpha+rgba[:,:,3]*(1-alpha)
 choices=pal[allowed].astype(float)/255
 cp=np.concatenate((choices[:,:3]*choices[:,3:],choices[:,3:]),axis=1)
 rp=rgba.copy();rp[:,:,:3]/=255
 dist=((rp[:,:,None,:]-cp[None,None,:,:])**2*np.array([1,1,1,2])).sum(-1)
 out=allowed[dist.argmin(-1)];out[rgba[:,:,3]<.03]=0
 canvas=np.zeros((h,w),dtype=np.uint8);x=(w-ww)//2;y=(h-hh)//2;canvas[y:y+hh,x:x+ww]=out
 yy,xx=np.where(pal[canvas][:,:,3]>0);assert xx.min()>=1 and xx.max()<w-1 and yy.min()>=0 and yy.max()<h
 return canvas,[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)]
def unsw(raw,w,h,nb):
 b=np.frombuffer(raw,np.uint8).reshape(h//8,w*nb//8//16,8,16).transpose(0,2,1,3).reshape(h,w*nb//8)
 if nb==8:return b.copy()
 a=np.empty((h,w),np.uint8);a[:,::2]=b&15;a[:,1::2]=b>>4;return a
def sw(a,nb):
 h,w=a.shape;b=a if nb==8 else a[:,::2]|(a[:,1::2]<<4)
 return b.reshape(h//8,8,w*nb//8//16,16).transpose(0,2,1,3).tobytes()
def main(iso):
 result=[];patches=[]
 with open(iso,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  def one(off,w,h,nb,bank,rects,tints,asset):
   pal=np.frombuffer(m[off-bank:off-bank+1024],np.uint8).reshape(256,4);raw=m[off:off+w*h*nb//8];a=unsw(raw,w,h,nb);assert sw(a,nb)==raw
   original=a.copy();edits=[]
   for t,x,y,rw,rh in rects:
    old=a[y:y+rh,x:x+rw].copy();allowed=np.unique(old);assert 0 in allowed
    patch,bbox=paint(t,rw,rh,pal,allowed,tints);a[y:y+rh,x:x+rw]=patch
    mask=np.zeros(a.shape,bool);mask[y:y+rh,x:x+rw]=True;edits.append(dict(text=t,uv=[x,y,rw,rh],bbox=bbox,palette_indices=allowed.tolist()))
   permitted=np.zeros(a.shape,bool)
   for _,x,y,rw,rh in rects:permitted[y:y+rh,x:x+rw]=True
   assert np.array_equal(a[~permitted],original[~permitted]);out=sw(a,nb);assert np.array_equal(unsw(out,w,h,nb),a)
   Image.fromarray(pal[a]).save(P/f'{asset}_{off}_preview.png')
   patches.append((off,out));result.append(dict(asset=asset,offset=off,bytes=len(out),before=sha(raw),after=sha(out),palette=sha(pal.tobytes()),edits=edits,changed_pixels=int(np.count_nonzero(original!=a))))
  # 9201 atlasing: exact original bank, 12 rects use texture 0, palette 1 (shadow for animation), main rendering uses first base palette.
  # Source rects x=0/w=256,h=32, y=64..416; all are retained.
  one(643773632,256,512,4,2048,[(n,0,64+32*i,256,32) for i,n in enumerate(NAMES)],[(35,25,17),(85,60,39),(222,207,188)],'Atlas584')
  # 9304 duplicate blocks, rectangle 5 is 104x48. Preserve EN VIVO in bottom half of rectangle.
  for off in (599078816,600864144):
   one(off,128,64,8,3072,[('Gran río Daros',0,0,104,25)],[(41,41,41),(41,41,41),(235,235,235)],'Atlas309')
 for off,b in patches:(P/f'geo_{off}.bin').write_bytes(b)
 (P/'geography_report.json').write_text(json.dumps(dict(font=Path(FONT).name,font_sha256=sha(Path(FONT).read_bytes()),size=SIZE,horizontal_scale=SCALE_X,outline_px=[1,2],locations=result),ensure_ascii=False,indent=2))
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main(sys.argv[1])
