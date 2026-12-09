#!/usr/bin/env python3
"""RC12M: rasterize whole names at fixed native metrics.
Usage: python compose_names.py name_EN_indices.png NimbusSans-Regular.otf outdir
Requires Pillow, numpy, scipy. Font is not distributed.
"""
import sys,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt
from numpy.lib.stride_tricks import sliding_window_view
sha=lambda b:hashlib.sha256(b).hexdigest()
im=Image.open(sys.argv[1]);a=np.array(im)
assert sha(a.tobytes())=="532d21373679a005c9d0bdb1b9e7ee61e57110217a4668123197e56114746ef2"
fontpath=Path(sys.argv[2])
assert sha(fontpath.read_bytes())=="7c25be4d78155523080ab85b10277150657ff7dabbcad7037bdd536c9b6d0d08"
f=ImageFont.truetype(str(fontpath),15.5)
pal=np.array(im.getpalette()[:48],np.uint8).reshape(16,3);alpha=np.frombuffer(im.info['transparency'],np.uint8);rgba=np.column_stack([pal,alpha])
assert sha(rgba.tobytes())=="682309dda4de99a97919cad9995c5c00ba6ff59006adc468019e3098c226b5c8"
def slot(k):return a[k%16*16:k%16*16+16,k//16*128:k//16*128+128]
labels=["????","Adell","Rozalin","Rozalin","Hanako","Taro","Mom","Dad","Axel","Director","Etna","Laharl","Flonne","Pvt. Prinny","Tink","Fubuki","Yukimaru","Masked Man","Masked Woman","Overlord Zenon","Overlord Zenon","Sammy"]
targets={2:"Rozy",6:"Mamá",7:"Papá",9:"Directora",13:"Escuadrón Prinny",17:"Hombre enmascarado",18:"Mujer enmascarada",19:"Rey demonio Zenon",20:"Rey demonio Zenon",21:"Tiburón"}
def features(s):
 b=np.where(s>=10,(s-9)/6,0).astype(np.float32)
 win=sliding_window_view(np.pad(b,3),(7,7))
 yy,xx=np.mgrid[-3:4,-3:4];w=np.exp(-(xx*xx+yy*yy)/7).astype(np.float32)
 return (win*w).reshape(-1,49)
feat=[];val=[]
for k in range(22):
 s=np.pad(slot(k),((4,4),(4,4)))
 m=(s<10)&(edt(s<10)<=3.5)
 feat.append(features(s)[m.ravel()]);val.append(s[m])
tree=cKDTree(np.concatenate(feat));vals=np.concatenate(val)
def render(s):
 canvas=Image.new('L',(256,26));ImageDraw.Draw(canvas).text((5,18),s,font=f,fill=255,anchor='ls')
 c=np.digitize(np.asarray(canvas),[24,84,144,176,208,240]).astype(np.uint8)
 c=np.where(c>0,c+9,0).astype(np.uint8)
 mask=(c==0)&(edt(c==0)<=3.5)
 _,idx=tree.query(features(c)[mask.ravel()],k=1)
 c[mask]=vals[idx]
 assert not c[[0,-1],:].any() and not c[:,[0,-1]].any()
 xs=np.where(c.any(0))[0]
 return np.pad(c[:,xs[0]:xs[-1]+1],((0,0),(2,2)))
R={k:render(t) for k,t in targets.items()}
items={k:R[k] if k in R else np.pad(slot(k),((5,5),(0,0))) for k in range(22)}
def ext(g):
 ys=np.where(g.any(1))[0];return int(ys[0]),int(ys[-1]+1)
wide=[k for k,g in items.items() if g.shape[1]>128]
small=sorted([k for k in items if k not in wide],key=lambda k:ext(items[k])[1]-ext(items[k])[0],reverse=True)
groups=[small[i:i+2] for i in range(0,len(small),2)]+[[k] for k in wide];groups.sort(key=min)
atlas=np.zeros((256,256),np.uint8);rects={};y=0
for group in groups:
 top=min(ext(items[k])[0] for k in group)-1;bottom=max(ext(items[k])[1] for k in group)+1;h=bottom-top
 for col,k in enumerate(group):
  g=items[k];w=256 if k in wide else 128;x=128*col;pad=(w-g.shape[1])//2
  assert pad>=0 and y+h<=256
  atlas[y:y+h,x+pad:x+pad+g.shape[1]]=g[top:bottom]
  assert not g[:top].any() and not g[bottom:].any()
  assert np.array_equal(atlas[y:y+h,x+pad:x+pad+g.shape[1]],g[top:bottom])
  assert not atlas[y,x:x+w].any() and not atlas[y+h-1,x:x+w].any()
  rects[k]={'label':targets.get(k,labels[k]),'x':x,'y':y,'w':w,'h':h,'baseline':17-top}
 y+=h
for k in range(22):
 if k not in R:
  r=rects[k];g=atlas[r['y']:r['y']+r['h'],r['x']:r['x']+128]
  assert np.array_equal(g[g.any(1)],slot(k)[slot(k).any(1)])
assert y==256 and sha(atlas.tobytes())=="f7760357e36bedff44b2b316196f03f64cae3b3dadcef81f22db01426c0d6334"
txp=bytes.fromhex("00010001100000001000010000000100")+rgba.tobytes()+(atlas[:,::2]|(atlas[:,1::2]<<4)).tobytes()
assert sha(txp)=="030e592f780868ce59c99b0dc19e6f635a3d4d88712f3392436f4b235da17ba6"
out=Path(sys.argv[3]);out.mkdir(exist_ok=True,parents=True)
(out/'name_ES_RC12M.txp').write_bytes(txp);(out/'rects.json').write_text(json.dumps(rects,ensure_ascii=False,indent=2))
Image.fromarray(rgba[atlas]).save(out/'name_ES_RC12M.png')
pi=Image.fromarray(atlas,mode='P');pi.putpalette(pal.flatten().tolist());pi.info['transparency']=bytes(alpha);pi.save(out/'name_ES_RC12M_indices.png')
assert np.array_equal(np.array(Image.open(out/'name_ES_RC12M_indices.png')),atlas)
