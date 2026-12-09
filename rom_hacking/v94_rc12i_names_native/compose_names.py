#!/usr/bin/env python3
"""RC12I: native indexed composition, no font or resampling.
python compose_names.py name_EN_indices.png output_directory
Requires NumPy, Pillow and SciPy.
"""
import numpy as np, pathlib, sys, hashlib, json
from PIL import Image
from scipy.ndimage import distance_transform_edt
def sha(b):return hashlib.sha256(b).hexdigest()
im=Image.open(sys.argv[1]);a=np.asarray(im)
assert sha(a.tobytes())=="532d21373679a005c9d0bdb1b9e7ee61e57110217a4668123197e56114746ef2"
labels=["????","Adell","Rozalin","Rozalin","Hanako","Taro","Mom","Dad","Axel","Director","Etna","Laharl","Flonne","Pvt. Prinny","Tink","Fubuki","Yukimaru","Masked Man","Masked Woman","Overlord Zenon","Overlord Zenon","Sammy"]
def slot(k):return a[k%16*16:k%16*16+16,k//16*128:k//16*128+128]
donors={'M':(17,22,34),'a':(4,50,57),'m':(6,69,82),'P':(13,29,37),'D':(9,38,48),'i':(9,49,51),'r':(13,69,74),'e':(17,57,64),'c':(9,64,71),'t':(10,58,63),'o':(4,80,89),'R':(2,42,50),'z':(2,59,66),'y':(13,92,100),'E':(10,50,58),'s':(17,42,49),'u':(16,87,95),'d':(17,64,73),'n':(19,108,115),'H':(4,40,50),'b':(15,59,67),'k':(16,52,59),'T':(5,49,59),'Z':(19,75,83),'l':(2,73,76),'S':(21,41,50)}
def core(k,l,r):
 s=slot(k)[:,l:r].copy();s[s<10]=0;return s
def shift(src,dy,hh=19):
 out=np.zeros((hh,src.shape[1]),np.uint8)
 for y in range(src.shape[0]):
  if 0<=y+dy<hh:out[y+dy]=src[y]
 return out
G={c:core(*v) for c,v in donors.items()};G['d']=core(7,69,77)
G={c:shift(s,1) for c,s in G.items()}
d=core(7,69,77);G['p']=shift(d[::-1,::-1],3)
j=np.zeros((19,5),np.uint8);j[:,3:5]=G['i'];j[13:17]=0
j[13,3:5]=[14,11];j[14,3:5]=[14,11];j[15,2:5]=[11,14,10];j[16,0:4]=[10,13,14,10];G['j']=j
for c,cc in [('a','á'),('o','ó')]:
 g=G[c].copy();mid=g.shape[1]//2
 g[1,mid+1:mid+3]=[12,14];g[2,mid:mid+2]=[12,15];g[3,mid-1:mid+1]=[11,13];G[cc]=g
F={'Director':shift(core(9,38,91),1),'Prinny':shift(core(13,60,100),1),'Zenon':shift(core(19,75,115),1),'Roz':shift(core(2,42,66),1)}
def trimx(g):
 x=np.where(g.any(0))[0];return g[:,x[0]:x[-1]+1]
G={k:trimx(g) for k,g in G.items()};F={k:trimx(g) for k,g in F.items()}
def outline(c):
 mask=c>0;dist=distance_transform_edt(~mask);out=np.zeros_like(c)
 for dd,idx in [(2.8,1),(2.24,2),(2,3),(1.42,5),(1.01,8)]:out[(dist<=dd)&~mask]=idx
 shadow=np.zeros_like(mask);shadow[1:,1:]=mask[:-1,:-1];ds=distance_transform_edt(~shadow)
 out[(ds<=1.42)&~mask]=np.maximum(out[(ds<=1.42)&~mask],7);out[mask]=c[mask];return out
def compose(text):
 parts=[];k=0
 while k<len(text):
  if text[k]==' ':parts.append(None);k+=1;continue
  f=next((f for f in F if text.startswith(f,k)),None)
  if f:parts.append(F[f]);k+=len(f)
  else:parts.append(G[text[k]]);k+=1
 x=4;placements=[]
 for part in parts:
  if part is None:x+=5;continue
  placements.append((x,part));x+=part.shape[1]+1
 c=np.zeros((23,x+3),np.uint8)
 for x,g in placements:c[2:21,x:x+g.shape[1]]=g
 o=outline(c);assert not o[0].any() and not o[-1].any() and not o[:,0].any() and not o[:,-1].any()
 return o
targets={2:"Rozy",6:"Mamá",7:"Papá",9:"Directora",13:"Escuadrón Prinny",17:"Hombre enmascarado",18:"Mujer enmascarada",19:"Rey demonio Zenon",20:"Rey demonio Zenon",21:"Tiburón"}
R={k:compose(t) for k,t in targets.items()}
items={k:R[k] if k in R else np.pad(slot(k),((3,4),(0,0))) for k in range(22)}
ext={}
for k,g in items.items():
 ys,xs=np.where(g>0);ext[k]=(int(ys.min()),int(ys.max()+1))
wide=[k for k in items if items[k].shape[1]>128];small=[k for k in items if k not in wide]
small.sort(key=lambda k:ext[k][1]-ext[k][0],reverse=True)
groups=[small[i:i+2] for i in range(0,len(small),2)]+[[k] for k in wide]
def rowextent(g):return min(ext[k][0] for k in g)-1,max(ext[k][1] for k in g)+1
palette=np.array(im.getpalette()[:48],np.uint8).reshape(16,3);alpha=np.frombuffer(im.info['transparency'],np.uint8);rgba=np.column_stack([palette,alpha])
assert sha(rgba.tobytes())=="682309dda4de99a97919cad9995c5c00ba6ff59006adc468019e3098c226b5c8"
out=pathlib.Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
groups.sort(key=min);atlas=np.zeros((256,256),np.uint8);rects={};y=0
for group in groups:
 top,bottom=rowextent(group);h=bottom-top
 for col,k in enumerate(group):
  w=256 if k in wide else 128;g=items[k][top:bottom];x=0 if k in wide else 128*col;pad=(w-g.shape[1])//2
  atlas[y:y+h,x+pad:x+pad+g.shape[1]]=g
  rects[k]={'label':targets.get(k,labels[k]),'x':x,'y':y,'w':w,'h':h,'baseline':15-top,'original_unchanged':k not in targets}
  assert not atlas[y,x:x+w].any() and not atlas[y+h-1,x:x+w].any()
  if k not in targets:assert np.array_equal(atlas[y+3-top:y+19-top,x:x+128],slot(k))
 y+=h
assert y==252
assert sha(atlas.tobytes())=="53a083c3ec328fbeb84331f7de840c62db3c3ecdb4be2e6365e816e998c645b4"
txp=bytes.fromhex("00010001100000001000010000000100")+rgba.tobytes()+(atlas[:,::2]|(atlas[:,1::2]<<4)).tobytes()
assert len(txp)==32848 and sha(txp)=="3709646f8f78979e9fb288869fa1af2179b006110db04fbd8afc02473b6130bf"
(out/'name_ES_RC12I.txp').write_bytes(txp)
(out/'rects.json').write_text(json.dumps(rects,ensure_ascii=False,indent=2)+'\n')
Image.fromarray(rgba[atlas]).save(out/'name_ES_RC12I.png')
pi=Image.fromarray(atlas,mode='P');pi.putpalette(palette.flatten().tolist());pi.info['transparency']=bytes(alpha);pi.save(out/'name_ES_RC12I_indices.png')
assert np.array_equal(np.asarray(Image.open(out/'name_ES_RC12I_indices.png')),atlas)
