#!/usr/bin/env python3
"""Native Spanish type at 8x -> original indexed PSP sprites. No generated art."""
from pathlib import Path
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from native_b import atlas,unsw,sw
S=8; O=Path(__file__).resolve().parent/'hd';O.mkdir(exist_ok=True)
FONT='/usr/share/fonts/truetype/artifacts/oswald/Oswald_700Bold.ttf'
SERIF='/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf'
R=Image.Resampling
def rawmask(text,font=FONT,height=36):
 f=ImageFont.truetype(font,height*20);bb=f.getbbox(text)
 a=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8));ImageDraw.Draw(a).text((4-bb[0],4-bb[1]),text,font=f,fill=255)
 a=a.crop(a.getbbox());return a.resize((round(a.width*height*S/a.height),height*S),R.LANCZOS)
def group(texts,height,limit,font=FONT):
 mm=[rawmask(t,font,height) for t in texts];factor=min(1,limit*S/max(m.width for m in mm))
 return [m.resize((max(1,round(m.width*factor)),m.height),R.LANCZOS) for m in mm]
def canvas(mask,w,h,x=None,y=None):
 a=Image.new('L',(w*S,h*S));x=(w*S-mask.width)//2 if x is None else round(x*S);y=(h*S-mask.height)//2 if y is None else round(y*S)
 assert min(x,y)>=0 and x+mask.width<=w*S and y+mask.height<=h*S
 a.paste(mask,(x,y));return a
def cov(im):return np.asarray(im.resize((im.width//S,im.height//S),R.LANCZOS),np.float32)/255
def outline(im,radius):return im.filter(ImageFilter.MaxFilter(2*round(radius*S)+1))
def alpha4(im,key):
 im.save(O/f'{key}_HD.png');return np.rint(cov(im)*15).astype(np.uint8)
def index_outline(im,pal,background,key,radius=1.4,opaque_bg=False):
 fill=cov(im);ol=np.maximum(fill,cov(outline(im,radius)))
 fg=pal[15].astype(float)/255;edge=pal[2 if opaque_bg else (10 if key.startswith('level') else 7)].astype(float)/255
 bg=pal[background].astype(float)/255
 def pre(v):return np.r_[v[:3]*v[3],v[3]]
 v=fill[...,None]*pre(fg)+(ol-fill)[...,None]*pre(edge)+(1-ol)[...,None]*pre(bg)
 p=pal.astype(float)/255;p=np.c_[p[:,:3]*p[:,3:4],p[:,3]]
 a=np.argmin(np.sum((v[...,None,:]-p[None,None,:,:])**2,axis=-1),axis=-1).astype(np.uint8);a[ol<.025]=background
 hd=Image.new('RGBA',im.size,tuple(pal[background]));lay=Image.new('RGBA',im.size,tuple((edge*255).astype('uint8')));lay.putalpha(outline(im,radius));hd=Image.alpha_composite(hd,lay);lay=Image.new('RGBA',im.size,tuple(pal[15]));lay.putalpha(im);hd=Image.alpha_composite(hd,lay);hd.save(O/f'{key}_HD.png')
 return a
def pal(b,a,i=0):
 n=1<<a['nb'];p=a['paloffs'][0]+i*n*4;return np.frombuffer(b[p:p+n*4],np.uint8).reshape(n,4).copy()
def plane(b,bi,ti=0):
 a=atlas(b,bi,ti);assert a['nb']==4;return a,unsw(a['raw'],a['w'],a['h'],a['nb'])
def put(b,a,q):
 z=sw(q,a['nb']);assert len(z)==len(a['raw']);return b[:a['o']]+z+b[a['o']+len(z):]
def bbox(q):
 yy,xx=np.where(q>1);return (int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1))
def save_preview(tag,old,new,palette,rect):
 x,y,w,h=rect
 for t,q in [('before',old),('after',new)]:Image.fromarray(palette[q[y:y+h,x:x+w]]).save(O/f'{tag}_{t}_native.png')
def bound_check(before,after,rects):
 m=np.zeros_like(before,dtype=bool)
 for x,y,w,h in rects:m[y:y+h,x:x+w]=True
 assert np.array_equal(before[~m],after[~m]);return int(np.count_nonzero(before!=after))
def vote(b,bi,jp):
 a,q=plane(b,bi);aj,jq=plane(jp,0);before=q.copy()
 assert a['hdr'][0]==9003 and a['uv']==aj['uv']
 p=pal(b,a,2);p3=pal(b,a,3);assert np.array_equal(p3,pal(jp,aj,3))
 ms=group(['APROB','RECHAZ','ADO'],36,84);rects=[(0,88,88,80),(88,88,88,80),(0,0,88,88)];boxes={}
 for tag,m,(x,y,w,h),cy,uv in zip(['APROB','RECHAZ','ADO'],ms,rects,[39,39,43],[11,13,12]):
  g=alpha4(canvas(m,w,h,1,cy-18),'voto_'+tag);q[y:y+h,x:x+w]=g;boxes[uv]=bbox(g)
  save_preview('voto_'+tag,before,q,p,(x,y,w,h))
 for n,(tag,m) in enumerate(zip(['A_FAVOR','EN_CONTRA'],group(['A FAVOR','EN CONTRA'],20,60))):
  g=alpha4(canvas(m,64,32),tag)
  for y in [96+n*32,160+n*32]:
   r=(192,y,64,32);q[y:y+32,192:256]=g;rects.append(r);save_preview(tag+'_'+str(y),before,q,p,r)
 q[168:224,:186]=jq[168:224,:186]
 q[180:216,23:166]=index_outline(canvas(group(['ASAMBLEA OSCURA'],23,137)[0],143,36),p3,12,'asamblea',radius=1.5,opaque_bg=True)
 rects.append((0,168,186,56));save_preview('asamblea',before,q,p3,(0,168,186,56))
 pp=q[168:224,:186];oldjp=jq[168:224,:186];mask=np.ones(pp.shape,bool);mask[12:48,23:166]=False
 assert np.array_equal(pp[mask],oldjp[mask]) and not np.any(pp[12:48,23:166]==0)
 changed=bound_check(before,q,rects);out=bytearray(put(b,a,q));pos=a['pos'];offs=struct.unpack_from('<9I',b,pos+24);trans=[]
 for i in range(a['hdr'][3]):
  t=struct.unpack_from('<6H',b,pos+offs[2]+i*12);uv=t[2]
  if uv not in (11,12,13):continue
  ptr=pos+offs[6]+16*t[3];x,y,px,py,sx,sy,angle,flags=struct.unpack_from('<8h',b,ptr);assert px==44 and angle==flags==0
  pre=11 if t[3]<=52 else 13;aa=boxes[pre];bb=boxes[12];sc=sx/100;w1=aa[2]-aa[0];w2=bb[2]-bb[0];l=-(w1+2+w2)*sc/2
  nx=round(l-(aa[0]-px)*sc) if uv!=12 else round(l+(w1+2)*sc-(bb[0]-px)*sc)
  struct.pack_into('<h',out,ptr,nx);trans.append([i,t[3],x,nx])
 assert len(trans)==32
 for pre in (11,13):
  aa,bb=boxes[pre],boxes[12]
  for sc in (1.88,2.,2.5,3.75):
   w1=aa[2]-aa[0];w2=bb[2]-bb[0];l=-(w1+2+w2)*sc/2
   xp=round(l-(aa[0]-44)*sc);xs=round(l+(w1+2)*sc-(bb[0]-44)*sc)
   left=xp+(aa[0]-44)*sc;right=xp+(aa[2]-44)*sc;sl=xs+(bb[0]-44)*sc;sr=xs+(bb[2]-44)*sc
   assert sl-right>=1 and abs((left+sr)/2)<=1
 an,check=plane(out,bi);assert np.array_equal(check,q) and an['uv']==a['uv'] and an['tex']==a['tex']
 allowed=[(a['o'],a['o']+len(a['raw']))]+[(pos+offs[6]+16*i,pos+offs[6]+16*i+2) for _,i,_,_ in trans];mask=np.zeros(len(out),bool)
 for l,r in allowed:mask[l:r]=True
 assert np.array_equal(np.frombuffer(b,np.uint8)[~mask],np.frombuffer(out,np.uint8)[~mask])
 return bytes(out),dict(id=9003,changed_indices=changed,boxes=boxes,transforms=trans,uv_unchanged=True,palettes_unchanged=True)
def culpable(b,bi):
 a,q=plane(b,bi);before=q.copy();assert a['hdr'][0]==9004
 q[:88,:136]=alpha4(canvas(group(['CULPABLE'],47,124)[0],136,88),'culpable')
 save_preview('culpable',before,q,pal(b,a),(0,0,136,88));changed=bound_check(before,q,[(0,0,136,88)])
 return put(b,a,q),dict(id=9004,changed_indices=changed,palettes_unchanged=True,uv_unchanged=True)
def level(b,bi):
 a,q=plane(b,bi);before=q.copy();assert a['hdr'][0]==9002
 p=pal(b,a)
 for i,(t,m) in enumerate(zip('NIVEL',group(list('NIVEL'),22,12,SERIF))):
  g=index_outline(canvas(m,16,32),p,0,'level_'+t,radius=1.15);assert not np.any(g[:,0]) and not np.any(g[:,-1]);q[:32,i*16:(i+1)*16]=g
 ar=Image.fromarray(np.where(before[:32,96:112]==15,255,0).astype(np.uint8)).resize((16*S,32*S),R.LANCZOS)
 q[:32,96:112]=index_outline(ar,p,0,'level_arrow',radius=.9)
 save_preview('nivel',before,q,p,(0,0,112,32));rects=[(0,0,80,32),(96,0,16,32)]
 for t,x,w,pj in [('¡MIRA!',144,40,3),('¿AYUDA?',192,48,5)]:
  g=alpha4(canvas(group([t],18,w-4)[0],w,24),'aviso_'+str(x));q[56:80,x:x+w]=g
  save_preview('aviso_'+str(x),before,q,pal(b,a,pj),(x,56,w,24));rects.append((x,56,w,24))
 changed=bound_check(before,q,rects)
 return put(b,a,q),dict(id=9002,changed_indices=changed,palettes_unchanged=True,uv_unchanged=True)
def difficulty(b,bi):
 a,q=plane(b,bi);before=q.copy();assert a['hdr'][0]==9007;p=pal(b,a)
 for t,m,(x,y) in zip(['DIFI','CUL','TAD'],group(['DIFI','CUL','TAD'],43,57),[(0,0),(64,0),(0,64)]):
  q[y:y+64,x:x+64]=index_outline(canvas(m,64,64),p,0,'dificultad_'+t,radius=1.6)
  save_preview('dificultad_'+t,before,q,p,(x,y,64,64))
 changed=bound_check(before,q,[(0,0,128,64),(0,64,64,64)])
 return put(b,a,q),dict(id=9007,changed_indices=changed,palettes_unchanged=True,uv_unchanged=True)
