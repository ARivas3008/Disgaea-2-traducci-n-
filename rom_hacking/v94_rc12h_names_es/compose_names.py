#!/usr/bin/env python3
"""Compose native speaker labels, no resizing or external font.
Usage: python compose_names.py original_US_name.txp original_JP.iso out
Dependencies: numpy, scipy, Pillow. Produces experimental TXP, never edits ISO.
"""
import hashlib,json,sys,struct
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image
def sha(b):return hashlib.sha256(b).hexdigest()
raw=Path(sys.argv[1]).read_bytes()
assert sha(raw)=="7f07816d510c9c013901446882311e6544372b1429d2d283ce7c300656c8c77e"
with Path(sys.argv[2]).open("rb") as f:
    f.seek(520048640);jraw=f.read(32848)
assert sha(jraw)=="ff90b02a0ee46615a3711318e09f59164c52c1b81faf1b9c6f0451b192d1344c"
out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
m=json.loads((Path(__file__).resolve().parent.parent/"v94_rc12g_names_en/manifest.json").read_text())
pal=np.frombuffer(raw[16:80],np.uint8).reshape(16,4)
b=np.frombuffer(raw[-32768:],np.uint8).reshape(32,8,8,16).transpose(0,2,1,3).reshape(256,128)
ii=np.empty((256,256),np.uint8);ii[:,::2]=b&15;ii[:,1::2]=b>>4
def slot(a,k):return a[(k%16)*16:(k%16+1)*16,(k//16)*128:(k//16+1)*128]
G={}
for c,(k,l,r) in m['glyph_crops'].items():
    a=slot(ii,k);core=a[:,l:r]>=10
    ys,xs=np.where(core);x0=l+xs.min();x1=l+xs.max()+1
    mask=np.zeros_like(a,dtype=bool);mask[:,l:r]=core
    other=(a>=10)&~mask
    dg=distance_transform_edt(~mask);do=distance_transform_edt(~other)
    g=np.where((dg<=do)&(dg<=3),a,0)[:,max(0,x0-2):min(128,x1+2)].copy()
    G[c]=(g,int(x1-x0))
G['p']=(G['b'][0][::-1].copy(),G['b'][1])
ig=G['i'][0];j=np.zeros((16,ig.shape[1]+2),dtype=np.uint8);j[:,2:]=ig
j[13:16,:]=0
for y,xs in [(12,[2,3,4]),(13,[2,3,4]),(14,[1,2,3]),(15,[0,1,2])]:
    for x in xs:
        if x<j.shape[1]:j[y,x]=max(j[y,x],13 if x in xs[1:] else 10)
G['j']=(j,G['i'][1]+2)
for c in 'ao':
    a,w=G[c];a=a.copy();mid=a.shape[1]//2
    for y,x,v in [(0,mid+1,12),(0,mid+2,14),(1,mid,11),(1,mid+1,15),(1,mid+2,9),(2,mid-1,10),(2,mid,14),(2,mid+1,9),(3,mid-1,8),(3,mid,8)]:
        if 0<=x<a.shape[1]:a[y,x]=max(a[y,x],v)
    G[{'a':'á','o':'ó'}[c]]=(a,w)
targets={2:"Rozy",6:"Mamá",7:"Papá",9:"Directora",13:"Escuadrón Prinny",17:"Hombre enmascarado",18:"Mujer enmascarada",19:"Rey demonio Zenon",20:"Rey demonio Zenon",21:"Tiburón"}
def trim(a):
    x=np.where(a.any(0))[0];return a[:,x[0]:x[-1]+1].copy()
def compose(t,gap=1,space=4):
    parts=[];x=2
    for c in t:
        if c==' ':x+=space;continue
        g,w=G[c];parts.append((x-2,g));x+=w+gap
    a=np.zeros((16,x+4),np.uint8)
    for x,g in parts:np.maximum(a[:,x:x+g.shape[1]],g,out=a[:,x:x+g.shape[1]])
    return trim(a)
rows={k:compose(t,space=2 if k==13 else 4) for k,t in targets.items()}
fixed=ii.copy();blocked=[]
for k,a in rows.items():
    if a.shape[1]>128:blocked.append(k);continue
    dst=slot(fixed,k);dst[:]=0;x=(128-a.shape[1])//2;dst[:,x:x+a.shape[1]]=a
assert blocked==[17,18,19,20]
full=fixed.copy();positions={k:[k//16*128,k%16*16,128,16] for k in range(22)}
for k,y in zip(range(12,16),range(6,10)):
    full[y*16:(y+1)*16,128:256]=slot(fixed,k);positions[k]=[128,y*16,128,16]
for k,y in zip(blocked,range(12,16)):
    full[(k%16)*16:(k%16+1)*16,128:256]=0
    full[y*16:(y+1)*16,:]=0
    a=rows[k];x=(256-a.shape[1])//2;full[y*16:(y+1)*16,x:x+a.shape[1]]=a
    positions[k]=[0,y*16,256,16]
for k in range(22):
    x,y,w,h=positions[k];a=full[y:y+h,x:x+w]
    assert np.array_equal(trim(a),rows[k]) if k in rows else np.array_equal(a,slot(ii,k))
expected={"name_ES_celdas_originales_PREVIEW":"4049a9a33d15aef73fd424b9bf0a120491c8061484898e7128c49711ad5b6d99","name_ES_reorganizado_256":"412d895ef08de3c374c3a1f574ca813fb6aa25b9a20ed3cb9a857431391f0705"}
for name,a in [('name_ES_celdas_originales_PREVIEW',fixed),('name_ES_reorganizado_256',full)]:
    txp=jraw[:16]+raw[16:80]+(a[:,::2]|(a[:,1::2]<<4)).tobytes()
    assert len(txp)==32848 and sha(txp)==expected[name]
    p=np.frombuffer(txp[80:],np.uint8).reshape(256,128);assert np.array_equal(p&15,a[:,::2]) and np.array_equal(p>>4,a[:,1::2])
    (out/(name+'.txp')).write_bytes(txp)
    Image.fromarray(pal[a]).save(out/(name+'.png'))
    p=Image.fromarray(a,mode="P");p.putpalette(pal[:,:3].flatten().tolist());p.info["transparency"]=bytes(pal[:,3]);p.save(out/(name+"_indices.png"))
    assert Image.open(out/(name+"_indices.png")).convert("RGBA").tobytes()==pal[a].tobytes()
(out/"nombres").mkdir(exist_ok=True)
for k in range(22):Image.fromarray(pal[rows.get(k,slot(ii,k))]).save(out/"nombres"/f"{k:02d}.png")
(out/"glifos").mkdir(exist_ok=True)
for c,(a,w) in G.items():Image.fromarray(pal[a]).save(out/"glifos"/f"U+{ord(c):04X}.png")
(out/"rects.json").write_text(json.dumps(positions,indent=2)+"\n")
print("22 labels; 10 edited; 4 overflow slots. No native renderer remap or reinsertion.")
