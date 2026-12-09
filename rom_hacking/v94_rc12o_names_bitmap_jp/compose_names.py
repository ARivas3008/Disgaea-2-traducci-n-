#!/usr/bin/env python3
"""Usage: python compose_names.py JP_glifos_1a1.webp name_EN_indices.png outdir"""
import sys,json,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import distance_transform_edt as edt
from scipy.spatial import cKDTree
from numpy.lib.stride_tricks import sliding_window_view
def sha(b):return hashlib.sha256(b).hexdigest()
source=Path(sys.argv[1]);assert sha(source.read_bytes())=='93fe5d30ccd6afe4b3ab7ca12275f47b9006350aa18d1bdd18690a478dc2442d'
j=np.array(Image.open(source).convert('RGBA'))[:,:,3];assert j.shape==(64,256)
im=Image.open(sys.argv[2]);en=np.array(im)
assert sha(en.tobytes())=='532d21373679a005c9d0bdb1b9e7ee61e57110217a4668123197e56114746ef2'
pal=np.array(im.getpalette()[:48],np.uint8).reshape(16,3);alpha=np.frombuffer(im.info['transparency'],np.uint8);rgba=np.column_stack([pal,alpha])
def slot(k):return en[k%16*16:k%16*16+16,k//16*128:k//16*128+128]
def features(s):
 b=np.where(s>=10,(s-9)/6,0).astype(np.float32)
 w=sliding_window_view(np.pad(b,3),(7,7))
 yy,xx=np.mgrid[-3:4,-3:4];wt=np.exp(-(xx*xx+yy*yy)/7).astype(np.float32)
 return (w*wt).reshape(-1,49)
feat=[];val=[]
for k in range(22):
 s=np.pad(slot(k),((4,4),(4,4)));m=(s<10)&(edt(s<10)<=3.5)
 feat.append(features(s)[m.ravel()]);val.append(s[m])
tree=cKDTree(np.concatenate(feat));vals=np.concatenate(val)
G={}
for k,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'):
 g=j[k//16*16:k//16*16+16,k%16*16:k%16*16+16].copy()
 xx=np.where(g.any(0))[0];G[c]=np.pad(g[:,xx[0]:xx[-1]+1],((4,4),(0,0)))
for c,cc in [('a','á'),('o','ó')]:
 g=G[c].copy();mid=g.shape[1]//2;accent=np.zeros_like(g)
 for y,dx,v in [(4,2,119),(5,1,238),(5,2,255),(6,0,238),(6,1,170),(6,-1,34)]:
  if 0<=mid+dx<g.shape[1]:accent[y,mid+dx]=v
 assert not ((accent>0)&(g>0)).any();G[cc]=np.maximum(g,accent)
def render_jp(s):
 x=4;canvas=np.zeros((24,300),np.uint8)
 for c in s:
  if c==' ':x+=5;continue
  g=G[c];canvas[:,x:x+g.shape[1]]=g;x+=g.shape[1]+1
 canvas=canvas[:,:x+4]
 a=np.digitize(canvas,[1,51,102,153,204,238]).astype(np.uint8)
 a=np.where(a>0,a+9,0).astype(np.uint8)
 m=(a==0)&(edt(a==0)<=3.5);_,ii=tree.query(features(a)[m.ravel()],k=1);a[m]=vals[ii]
 assert not a[[0,-1],:].any() and not a[:,[0,-1]].any()
 return a
labels=["????","Adell","Rozy","Rozalin","Hanako","Taro","Mamá","Papá","Axel","Directora","Etna","Laharl","Flonne","Escuadrón Prinny","Tink","Fubuki","Yukimaru","Hombre enmascarado","Mujer enmascarada","Rey demonio Zenon","Rey demonio Zenon","Tiburón"]
items={0:np.pad(slot(0),((4,4),(0,0)))}
for k in range(1,22):items[k]=render_jp(labels[k])
def trim(g):
 yy,xx=np.where(g!=0);l=max(0,int(xx.min())-1);r=min(g.shape[1],int(xx.max())+2)
 top=min(3,int(yy.min())-1);bot=max(21,int(yy.max())+2)
 return g[top:bot,l:r],15-top
trimmed={k:trim(g) for k,g in items.items()}
trimmed={k:(np.pad(g,((13-b,0),(0,0))),13) for k,(g,b) in trimmed.items()}
shelves=[]
for k in sorted([k for k in trimmed if k!=20],key=lambda k:(-trimmed[k][0].shape[0],-trimmed[k][0].shape[1])):
 g,b=trimmed[k];h,w0=g.shape
 for sh in shelves:
  if sh['h']==h and sh['w']+w0<=256:sh['ids'].append(k);sh['w']+=w0;break
 else:shelves.append({'h':h,'w':w0,'ids':[k]})
atlas=np.zeros((256,256),np.uint8);rects={};y=0
for sh in shelves:
 x=0
 for k in sh['ids']:
  g,b=trimmed[k];h,w0=g.shape
  assert not g[[0,-1],:].any() and not g[:,[0,-1]].any()
  atlas[y:y+h,x:x+w0]=g
  rects[k]={'label':labels[k],'x':x,'y':y,'w':w0,'h':h,'baseline':b};x+=w0
 y+=sh['h']
rects[20]=dict(rects[19])
for k,r in rects.items():
 assert np.array_equal(atlas[r['y']:r['y']+r['h'],r['x']:r['x']+r['w']],trimmed[k][0])
assert y==155
txp=bytes.fromhex("00010001100000001000010000000100")+rgba.tobytes()+(atlas[:,::2]|(atlas[:,1::2]<<4)).tobytes()
assert sha(txp)=="53d5c3e96621177b909a0eea6fb27ff78e8fdb12eb6c3e3e31b12dfe4348d860"
out=Path(sys.argv[3]);out.mkdir(exist_ok=True)
(out/'name_ES_RC12O.txp').write_bytes(txp)
Image.fromarray(rgba[atlas]).save(out/'name_ES_RC12O.png')
(out/'rects.json').write_text(json.dumps(rects,ensure_ascii=False,indent=2))
