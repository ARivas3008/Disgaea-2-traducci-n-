#!/usr/bin/env python3
"""Second native visual candidate. Use original JP/US MOV00.PMF, no ISO writes."""
import sys,hashlib,subprocess
from pathlib import Path
import numpy as np
import cv2
from PIL import Image,ImageDraw
jp,en,out=map(Path,sys.argv[1:])
out.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256(jp.read_bytes()).hexdigest()=="e0abe4bb6f8070268dd89eed2a86d2efd171f751db60e936b9731e6a93183752"
assert hashlib.sha256(en.read_bytes()).hexdigest()=="b78f0aecdae5486b8798c39a4820528660944edd3931a8e83d4474514f276191"
def frames(p,t="6.0",fps="10"):
    b=subprocess.check_output(["ffmpeg","-v","error","-i",str(p),"-t",t,"-vf","fps="+fps,"-f","rawvideo","-pix_fmt","rgb24","-"])
    return np.frombuffer(b,np.uint8).reshape(-1,272,480,3)
J=frames(jp);E=frames(en)
j=np.median(J[12:45],axis=0).astype(np.uint8)
e=np.median(E[12:45],axis=0).astype(np.uint8)
def alpha(im):
    a=im.astype(float);s=a[:,:,2]-.70*a[:,:,0]
    return np.clip((s-7)/59,0,1)*np.clip((a[:,:,2]-75)/125,0,1)
ae=alpha(e);aj=alpha(j)
boxes={
'a':(105,202,10,9,210),'c':(232,173,7,9,181),'d':(193,168,8,13,181),
'e':(113,172,8,9,181),'f':(268,166,10,15,181),'g':(216,229,8,15,238),
'h':(326,168,8,13,181),'i':(204,169,3,12,181),'l':(217,27,3,17,44),
'm':(184,37,13,8,44),'n':(116,203,7,8,210),'o':(221,37,8,8,44),
'p':(261,36,8,14,44),'r':(175,172,8,9,181),'s':(298,36,7,9,44),
't':(215,165,8,16,181),'u':(199,203,8,8,210),'y':(198,37,10,16,44),
'!':(311,28,4,16,44),',':(204,235,4,6,239)}
def extract_glyph(x,y,w,h,bl):
    pad=2
    v=ae[y-pad:y+h+pad,x-pad:x+w+pad].copy()
    seed=np.zeros_like(v,dtype=bool);seed[pad:pad+h,pad:pad+w]=True
    n,l,st,_=cv2.connectedComponentsWithStats((v>.30).astype(np.uint8))
    ids=np.unique(l[seed&(v>.36)]);ids=ids[ids!=0]
    core=np.isin(l,ids)&seed
    gate=cv2.dilate(core.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))).astype(bool)
    other=(l!=0)&(~np.isin(l,ids))
    v=np.where(gate&~other,v,0)
    v=np.clip((v-.09)/.89,0,1)
    v=cv2.GaussianBlur(v.astype(np.float32),(3,3),.38)
    return v,bl-(y-pad)
g={c:extract_glyph(*b) for c,b in boxes.items()}
for new,old in [('b','d'),('q','p')]:
    v,bl=g[old];g[new]=(v[:,::-1].copy(),bl)
def stroke(w,h,paths,bl,thick=2.3):
    s=6;im=Image.new('L',(w*s,h*s),0);d=ImageDraw.Draw(im)
    for pts in paths:
        xy=[(round(x*s),round(y*s)) for x,y in pts]
        d.line(xy,fill=255,width=round(thick*s),joint='curve')
        r=thick*s/2
        for x,y in (xy[0],xy[-1]):d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    return np.asarray(im.resize((w,h),Image.Resampling.LANCZOS),np.float32)/255,bl
g['A']=stroke(16,19,[[(3,15),(8,2),(13,15)],[(5,10),(11,10)]],16)
g['J']=stroke(13,19,[[(9,2),(9,12),(7,15),(4,15),(2,12)]],16)
g['Y']=stroke(15,19,[[(2,2),(7,9),(13,2)],[(7,9),(7,15)]],16)
g['j']=stroke(7,19,[[(4,2),(4,2.2)],[(4,6),(4,13),(3,16),(1.6,16)]],13,2)
g['.']=stroke(5,5,[[(2,2),(2,2.1)]],3,2.3)
for c,new in [('a','á'),('o','ó')]:
    v,bl=g[c];b=np.zeros((v.shape[0]+4,v.shape[1]),np.float32);b[4:]=v
    m,_=stroke(7,6,[[(2,4),(4.6,1.5)]],5,1.7);x=(b.shape[1]-7)//2
    b[:6,x:x+7]=np.maximum(b[:6,x:x+7],m);g[new]=(b,bl+4)
v,bl=g['!'];g['¡']=(v[::-1].copy(),v.shape[0]-bl+10)
def trim_g(v,bl):
    y,x=np.where(v>.035)
    x0=max(0,x.min()-1);x1=min(v.shape[1],x.max()+2)
    return v[:,x0:x1],bl
g={c:trim_g(*p) for c,p in g.items()}
boxes.update({'c':(360,173,8,9,181),'h':(334,195,8,15,210),'t':(231,195,8,15,210),'n':(232,173,7,9,181),'a':(240,36,9,9,44)})
for c in ['c','h','t','n','a']:
    v,bl=extract_glyph(*boxes[c]);g[c]=trim_g(v,bl)
diff=np.max(np.abs(j.astype(float)-e.astype(float)),axis=2)
def text_region(a,rects):
    m=np.zeros(a.shape,np.uint8)
    for x0,y0,x1,y1 in rects:
        m[y0:y1,x0:x1]=((a[y0:y1,x0:x1]>.33)&(diff[y0:y1,x0:x1]>11)).astype(np.uint8)
    return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))).astype(bool)
mj=text_region(aj,[(153,27,324,50),(112,176,365,195),(131,198,346,218),(120,219,365,241)])
me=text_region(ae,[(153,25,317,54),(100,163,406,189),(104,190,386,220),(162,217,324,246)])
dist=cv2.distanceTransform(mj.astype(np.uint8),cv2.DIST_L2,5)
w=np.clip(dist/2,0,1)*(~me)
base=np.uint8(np.round(j*(1-w[...,None])+e*w[...,None]))
joint=mj&me
base=cv2.inpaint(base,joint.astype(np.uint8)*255,4,cv2.INPAINT_TELEA)
lines=["A los que están ante la pantalla","Jueguen con la habitación iluminada","y más lejos de la pantalla que yo.","¡Y ahora, a jugar!"]
def compose_line(s):
    widths=[5 if c==' ' else max(1,g[c][0].shape[1]-1) for c in s]
    m=np.zeros((40,sum(widths)+2),np.float32);x=0
    for c,w in zip(s,widths):
        if c!=' ':
            v,bl=g[c];y=23-bl
            m[y:y+v.shape[0],x:x+v.shape[1]]=np.maximum(m[y:y+v.shape[0],x:x+v.shape[1]],v)
        x+=w
    return m
mask=np.zeros((272,480),np.float32)
for s,bl in zip(lines,[44,181,210,239]):
    m=compose_line(s)
    if m.shape[1]>310:m=cv2.resize(m,(310,m.shape[0]),interpolation=cv2.INTER_AREA)
    x=(480-m.shape[1])//2;y=bl-23
    mask[y:y+40,x:x+m.shape[1]]=np.maximum(mask[y:y+40,x:x+m.shape[1]],m)
def blend(arr,c,alpha):return arr*(1-alpha[:,:,None])+np.array(c)[None,None,:]*alpha[:,:,None]
outline=cv2.GaussianBlur(cv2.dilate(mask,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))),(3,3),.48)
shadow=cv2.GaussianBlur(cv2.dilate(mask,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))),(7,7),1.4)*.67
result=np.uint8(np.clip(blend(blend(blend(base.astype(float),(48,30,28),shadow),(55,40,38),outline*.76),(245,231,236),mask),0,255))
Image.fromarray(result).save(out/"MOV00_advertencia_ES_pulida_v2.png")
vf=frames(jp,"5.8","30000/1001")
ratios=np.clip(vf[:,65:150,75:100,:].mean(axis=(1,2,3))/j[65:150,75:100,:].mean(),0,1.05)
delta=result.astype(np.int16)-j.astype(np.int16)
outframes=np.clip(vf.astype(np.float32)+ratios[:,None,None,None]*delta[None,:,:,:],0,255).astype(np.uint8)
outframes[167:]=vf[167:]
subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","480x272","-r","30000/1001","-i","-","-c:v","libx264","-crf","16","-pix_fmt","yuv420p","-movflags","+faststart",str(out/"MOV00_advertencia_ES_pulida_v2.mp4")],input=outframes.tobytes(),check=True)
print("frames",len(vf),"joint",int(joint.sum()),"changed",int(np.any(result!=j,axis=2).sum()))
