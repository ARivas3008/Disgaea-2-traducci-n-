#!/usr/bin/env python3
"""RC12K native name atlas; python compose_names.py name_EN_indices.png output_dir"""
import sys,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from numpy.lib.stride_tricks import sliding_window_view
def sha(b):return hashlib.sha256(b).hexdigest()
im=Image.open(sys.argv[1]);a=np.array(im)
assert im.mode=="P" and a.shape==(256,256) and sha(a.tobytes())=="532d21373679a005c9d0bdb1b9e7ee61e57110217a4668123197e56114746ef2"
labels=["????","Adell","Rozalin","Rozalin","Hanako","Taro","Mom","Dad","Axel","Director","Etna","Laharl","Flonne","Pvt. Prinny","Tink","Fubuki","Yukimaru","Masked Man","Masked Woman","Overlord Zenon","Overlord Zenon","Sammy"]
def slot(k):return a[k%16*16:k%16*16+16,k//16*128:k//16*128+128]
pal=np.array(im.getpalette()[:48],np.uint8).reshape(16,3);alpha=np.frombuffer(im.info['transparency'],np.uint8);rgba=np.column_stack([pal,alpha])
assert sha(rgba.tobytes())=="682309dda4de99a97919cad9995c5c00ba6ff59006adc468019e3098c226b5c8"
D={'R':(2,42,51),'o':(19,99,107),'z':(2,59,66),'y':(13,92,100),'M':(17,22,34),'a':(4,50,57),'m':(18,91,103),'P':(13,60,68),'D':(9,38,48),'i':(13,74,76),'r':(9,86,91),'e':(9,56,64),'c':(9,64,72),'t':(9,72,77),'E':(10,50,58),'s':(17,42,49),'u':(16,87,95),'d':(7,69,77),'n':(19,108,115),'H':(4,40,50),'b':(15,59,68),'T':(5,49,59),'Z':(19,75,83),'l':(19,46,48),'S':(21,41,50)}
F={'Director':(9,38,91),'Prinny':(13,60,100),'Zenon':(19,75,115),'Roz':(2,42,66)}
def cut(k,l,r):
 s=np.pad(slot(k),((3,5),(4,4)));l+=4;r+=4
 m=np.zeros_like(s,bool);m[:,l:r]=s[:,l:r]>=10
 other=(s>=10)&~m
 dist=distance_transform_edt(~m);dist2=distance_transform_edt(~other)
 g=np.where((dist<=dist2)&(dist<=4),s,0)[:,l-3:r+3].copy()
 assert np.array_equal(g[:,3:r-l+3][m[:,l:r]],s[:,l:r][m[:,l:r]])
 return g,r-l
G={c:cut(*v) for c,v in D.items()};G.update({c:cut(*v) for c,v in F.items()})
def features(s):
 b=np.where(s>=10,s-9,0).astype(np.float32)
 w=sliding_window_view(np.pad(b,3),(7,7))
 yy,xx=np.mgrid[-3:4,-3:4];weights=np.exp(-(xx*xx+yy*yy)/8).astype(np.float32)
 return (w*weights).reshape(-1,49)
feat=[];vals=[]
for k in range(22):
 s=np.pad(slot(k),((3,5),(4,4)))
 m=(s<10)&(distance_transform_edt(s<10)<=4)
 feat.append(features(s)[m.ravel()]);vals.append(s[m])
tree=cKDTree(np.concatenate(feat));vals=np.concatenate(vals)
def native_shadow(core):
 mask=core>=10;out=core.copy();m=(~mask)&(distance_transform_edt(~mask)<=4)
 _,idx=tree.query(features(core)[m.ravel()],k=1)
 out[m]=vals[idx];return out
def ink(g):return np.where(g>=10,g,0).astype(np.uint8)
b,w=G['b'];G['p']=(native_shadow(ink(b)[::-1].copy()),w)
ig,iw=G['i'];j=np.zeros((24,9),np.uint8);j[:,4:6]=ink(ig)[:,3:5]
j[16:,:]=0
j[16,4:6]=[14,11];j[17,3:6]=[10,14,10];j[18,2:5]=[11,14,11]
G['j']=(native_shadow(j),3)
priority=np.where(np.arange(16)>=10,256+np.arange(16),alpha.astype(int))
for c,cc in [('a','á'),('o','ó')]:
 g,w=G[c];acc=np.zeros_like(g);mid=3+w//2
 acc[3,mid+1:mid+3]=[12,14];acc[4,mid:mid+2]=[12,15];acc[5,mid-1:mid+1]=[11,13]
 acc=native_shadow(acc)
 G[cc]=(np.where(priority[acc]>priority[g],acc,g).astype(np.uint8),w)
targets={2:"Rozy",6:"Mamá",7:"Papá",9:"Directora",13:"Escuadrón Prinny",17:"Hombre enmascarado",18:"Mujer enmascarada",19:"Rey demonio Zenon",20:"Rey demonio Zenon",21:"Tiburón"}
def compose(t):
 x=4;k=0;parts=[]
 while k<len(t):
  if t[k]==' ':x+=4;k+=1;continue
  f=next((f for f in F if t.startswith(f,k)),None) or t[k]
  g,w=G[f];parts.append((x-3,g));x+=w+1;k+=len(f)
 out=np.zeros((24,x+5),np.uint8)
 for x,g in parts:
  sub=out[:,x:x+g.shape[1]]
  assert sub.shape==g.shape and not ((sub>=10)&(g>=10)).any()
  sub[:]=np.where(priority[g]>priority[sub],g,sub)
 return out
rows={k:compose(t) for k,t in targets.items()}
items={k:rows[k] if k in rows else np.pad(slot(k),((3,5),(0,0))) for k in range(22)}
for k,g in list(items.items()):
 if k in rows:
  x=np.where(g.any(0))[0];items[k]=np.pad(g[:,x[0]:x[-1]+1],((0,0),(1,1)))
wide=[k for k,g in items.items() if g.shape[1]>128];small=[k for k in items if k not in wide]
def ext(g):
 y=np.where(g.any(1))[0];return int(y[0]),int(y[-1]+1)
small.sort(key=lambda k:ext(items[k])[1]-ext(items[k])[0],reverse=True)
groups=[small[i:i+2] for i in range(0,len(small),2)]+[[k] for k in wide];groups.sort(key=min)
atlas=np.zeros((256,256),np.uint8);rects={};y=0
for group in groups:
 top=min(ext(items[k])[0] for k in group)-1;bottom=max(ext(items[k])[1] for k in group)+1;h=bottom-top
 for col,k in enumerate(group):
  g=items[k];w=256 if k in wide else 128;x=col*128;pad=(w-g.shape[1])//2
  assert pad>=0
  atlas[y:y+h,x+pad:x+pad+g.shape[1]]=g[top:bottom]
  assert not atlas[y,x:x+w].any() and not atlas[y+h-1,x:x+w].any()
  assert np.array_equal(atlas[y:y+h,x+pad:x+pad+g.shape[1]],g[top:bottom])
  assert not g[:top].any() and not g[bottom:].any()
  rects[k]={"label":targets.get(k,labels[k]),"x":x,"y":y,"w":w,"h":h,"native_baseline":15-top,"original_unchanged":k not in targets}
 y+=h
assert y==242
for k in range(22):
 if k not in targets:
  r=rects[k];part=atlas[r['y']:r['y']+r['h'],r['x']:r['x']+128];s=slot(k)
  assert np.array_equal(part[part.any(1)],s[s.any(1)])
assert sha(atlas.tobytes())=="f2da6afa7c5a3d4b434f970c0457cd587f06e8a45a55dadecce2d4061175afe7"
txp=bytes.fromhex("00010001100000001000010000000100")+rgba.tobytes()+(atlas[:,::2]|(atlas[:,1::2]<<4)).tobytes()
assert len(txp)==32848 and sha(txp)=="c4b73b0320ec428c2ffc9ea81d60db163ef37035b4a25ddcaddabeecb45def63"
b=np.frombuffer(txp[80:],np.uint8).reshape(256,128);assert np.array_equal(b&15,atlas[:,::2]) and np.array_equal(b>>4,atlas[:,1::2])
out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
(out/'name_ES_RC12K.txp').write_bytes(txp)
(out/'rects.json').write_text(json.dumps(rects,ensure_ascii=False,indent=2)+'\n')
Image.fromarray(rgba[atlas]).save(out/'name_ES_RC12K.png')
pi=Image.fromarray(atlas,mode='P');pi.putpalette(pal.flatten().tolist());pi.info['transparency']=bytes(alpha);pi.save(out/'name_ES_RC12K_indices.png')
assert np.array_equal(np.asarray(Image.open(out/'name_ES_RC12K_indices.png')),atlas)
print("RC12K: 22 labels, 12 untouched, 10 edited; verified hashes")
