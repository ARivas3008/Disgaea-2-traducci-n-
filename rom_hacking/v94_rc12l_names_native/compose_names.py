#!/usr/bin/env python3
"""RC12L native indexed name texture. Usage: python compose_names.py name_EN_indices.png outdir."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
def sha(b):return hashlib.sha256(b).hexdigest()
im=Image.open(sys.argv[1]);a=np.array(im)
assert im.mode=="P" and a.shape==(256,256) and sha(a.tobytes())=="532d21373679a005c9d0bdb1b9e7ee61e57110217a4668123197e56114746ef2"
def slot(k):return a[k%16*16:k%16*16+16,k//16*128:k//16*128+128]
pal=np.array(im.getpalette()[:48],np.uint8).reshape(16,3);alpha=np.frombuffer(im.info['transparency'],np.uint8);rgba=np.column_stack([pal,alpha])
assert sha(rgba.tobytes())=="682309dda4de99a97919cad9995c5c00ba6ff59006adc468019e3098c226b5c8"
D={'R':(2,43,50),'o':(5,71,78),'z':(2,60,66),'y':(13,92,100),'M':(17,22,34),'a':(10,73,79),'m':(6,69,81),'P':(13,29,37),'D':(7,52,61),'i':(13,74,76),'r':(9,86,90),'e':(17,57,64),'c':(9,64,71),'t':(9,72,77),'E':(10,50,58),'s':(17,43,49),'u':(16,45,51),'d':(17,65,72),'n':(17,100,106),'H':(4,41,49),'b':(15,60,67),'T':(5,50,58),'Z':(19,75,83),'l':(12,52,53),'S':(21,42,50)}
def donor(k,l,r):
    s=np.pad(slot(k),((3,5),(5,5)));seed=s>=12
    selected=seed.copy();selected[:,:l+5]=False;selected[:,r+5:]=False
    ds=edt(~selected);do=edt(~(seed&~selected))
    g=np.where(ds<do,s,0).astype(np.uint8)
    x=np.indices(s.shape)[1];ties=(ds==do)&(s>=10)&(x>=l+5)&(x<r+5)
    g[ties]=s[ties];g[ds>5]=0
    xs=np.where(g.any(0))[0];g=g[:,xs[0]:xs[-1]+1]
    assert np.count_nonzero(g>=12)==selected.sum()
    return g
G={c:donor(*v) for c,v in D.items()}
def fullword(k):
    g=np.pad(slot(k),((3,5),(0,0)));xs=np.where(g.any(0))[0]
    return g[:,xs[0]:xs[-1]+1].copy()
F={'Director':fullword(9),'Prinny':donor(13,60,100),'Zenon':donor(19,75,115),'Roz':donor(2,43,66),'ar':donor(5,59,71),'en':donor(19,84,98)}
priority=np.where(np.arange(16)>=10,256+np.arange(16),alpha.astype(int))
def merge(dst,src):dst[:]=np.where(priority[src]>priority[dst],src,dst)
def bbox(g,th=10):
    y,x=np.where(g>=th);return int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)
def shift_y(g,dy):
    out=np.zeros_like(g);ys=np.where(g.any(1))[0]
    assert ys[0]+dy>=0 and ys[-1]+dy<g.shape[0]
    out[ys+dy]=g[ys];return out
rot=donor(7,70,77)[::-1,::-1].copy()
G['p']=shift_y(rot,7-bbox(rot)[1])
i=G['i'];j=np.zeros((24,8),np.uint8);j[:,4:4+i.shape[1]]=i
j[16:20]=0;j[16,3:7]=[2,12,13,7];j[17,2:7]=[2,11,15,10,3];j[18,1:6]=[1,10,14,10,2];j[19,1:5]=[1,3,5,1];G['j']=j
for c,cc in [('a','á'),('o','ó')]:
    g=G[c].copy();mid=(bbox(g)[0]+bbox(g)[2])//2;accent=np.zeros_like(g)
    for y,dx,v in [(1,2,1),(2,1,7),(2,2,13),(2,3,3),(3,0,7),(3,1,15),(3,2,11),(3,3,1),(4,-1,4),(4,0,13),(4,1,10),(4,2,2),(5,-1,1),(5,0,3),(5,1,2)]:
        x=mid+dx
        if 0<=x<g.shape[1]:accent[y,x]=v
    merge(g,accent);G[cc]=g
for c in 'ed':assert not (G[c][:,[0,-1]]>=10).any()
targets={2:"Rozy",6:"Mamá",7:"Papá",9:"Directora",13:"Escuadrón Prinny",17:"Hombre enmascarado",18:"Mujer enmascarada",19:"Rey demonio Zenon",20:"Rey demonio Zenon",21:"Tiburón"}
labels=["????","Adell","Rozalin","Rozalin","Hanako","Taro","Mom","Dad","Axel","Director","Etna","Laharl","Flonne","Pvt. Prinny","Tink","Fubuki","Yukimaru","Masked Man","Masked Woman","Overlord Zenon","Overlord Zenon","Sammy"]
def compose(t):
    out=np.zeros((24,512),np.uint8);pen=4;k=0;placements=[]
    while k<len(t):
        if t[k]==' ':pen+=5;k+=1;continue
        f=next((x for x in sorted(F,key=len,reverse=True) if t.startswith(x,k)),None) or t[k]
        g=F[f] if f in F else G[f];x0,y0,x1,y1=bbox(g);x=pen-x0
        sub=out[:,x:x+g.shape[1]];assert not ((sub>=10)&(g>=10)).any()
        merge(sub,g);placements.append((f,x,g.copy()));pen+=x1-x0+1;k+=len(f)
    xs=np.where(out.any(0))[0];out=out[:,:xs[-1]+4]
    for f,x,g in placements:
        mask=g>=10;assert np.array_equal(out[:,x:x+g.shape[1]][mask],g[mask]),f
    assert not out[:,0].any() and not out[:,-1].any();return out
R={k:compose(t) for k,t in targets.items()};items={}
for k in range(22):
    g=R[k] if k in R else np.pad(slot(k),((3,5),(0,0)))
    if k in R:
        xs=np.where(g.any(0))[0];g=np.pad(g[:,xs[0]:xs[-1]+1],((0,0),(2,2)))
    items[k]=g
def ext(g):
    ys=np.where(g.any(1))[0];return int(ys[0]),int(ys[-1]+1)
wide=[k for k,g in items.items() if g.shape[1]>128];small=[k for k in items if k not in wide]
small.sort(key=lambda k:ext(items[k])[1]-ext(items[k])[0],reverse=True)
groups=[small[i:i+2] for i in range(0,len(small),2)]+[[k] for k in wide];groups.sort(key=min)
atlas=np.zeros((256,256),np.uint8);rects={};y=0
for group in groups:
    top=min(ext(items[k])[0] for k in group)-1;bottom=max(ext(items[k])[1] for k in group)+1;h=bottom-top
    for col,k in enumerate(group):
        g=items[k];w=256 if k in wide else 128;x=128*col;pad=(w-g.shape[1])//2
        assert pad>=0 and y+h<=256 and not g[:top].any() and not g[bottom:].any()
        atlas[y:y+h,x+pad:x+pad+g.shape[1]]=g[top:bottom]
        assert np.array_equal(atlas[y:y+h,x+pad:x+pad+g.shape[1]],g[top:bottom])
        assert not atlas[y,x:x+w].any() and not atlas[y+h-1,x:x+w].any()
        rects[k]={'label':targets.get(k,labels[k]),'x':x,'y':y,'w':w,'h':h,'baseline':15-top}
    y+=h
assert y==241
for k in range(22):
    if k not in R:
        r=rects[k];g=atlas[r['y']:r['y']+r['h'],r['x']:r['x']+128]
        assert np.array_equal(g[g.any(1)],slot(k)[slot(k).any(1)])
assert sha(atlas.tobytes())=="baac98b05b472de6dfe75145155799bae7cedb8defce20df973bc6ac32cdb684"
txp=bytes.fromhex("00010001100000001000010000000100")+rgba.tobytes()+(atlas[:,::2]|(atlas[:,1::2]<<4)).tobytes()
assert len(txp)==32848 and sha(txp)=="1b355d23aae405f4899bc9487e45903b6a5c37c088c7c79a445106d2a84ceceb"
out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
(out/'name_ES_RC12L.txp').write_bytes(txp);(out/'rects.json').write_text(json.dumps(rects,ensure_ascii=False,indent=2))
Image.fromarray(rgba[atlas]).save(out/'name_ES_RC12L.png')
p=Image.fromarray(atlas,mode='P');p.putpalette(pal.flatten().tolist());p.info['transparency']=bytes(alpha);p.save(out/'name_ES_RC12L_indices.png')
assert np.array_equal(np.asarray(Image.open(out/'name_ES_RC12L_indices.png')),atlas)
