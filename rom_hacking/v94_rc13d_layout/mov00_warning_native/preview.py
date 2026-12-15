#!/usr/bin/env python3
"""Reproduce the Spanish warning preview from locally extracted JP and US MOV00.PMF.
Requires ffmpeg, numpy, Pillow, opencv-python. Does not modify or rebuild a PMF/ISO.
Usage: python preview.py JP_MOV00.PMF US_MOV00.PMF output_directory
"""
import sys, hashlib, subprocess
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args): return subprocess.run(["ffmpeg","-hide_banner","-loglevel","error",*args],check=True,stdout=subprocess.PIPE).stdout
jp,en,out=map(Path,sys.argv[1:])
assert sha(jp)=="e0abe4bb6f8070268dd89eed2a86d2efd171f751db60e936b9731e6a93183752"
assert sha(en)=="b78f0aecdae5486b8798c39a4820528660944edd3931a8e83d4474514f276191"
out.mkdir(parents=True,exist_ok=True)
def frame(p):
    return np.frombuffer(run(["-ss","2.0","-i",str(p),"-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"]),np.uint8).reshape(272,480,3)
J=frame(jp);E=frame(en)
def textfill(a):
    ar=a.astype(float)
    return np.clip((ar[:,:,2]-.72*ar[:,:,0]-6)/27,0,1)*np.clip((ar[:,:,2]-95)/55,0,1)
a=textfill(E);ja=textfill(J)
boxes={
'a':(106,115,200,212,210),'c':(360,369,171,183,181),'d':(192,202,166,183,181),
'e':(113,122,171,183,181),'f':(267,277,165,183,182),'g':(215,225,228,245,238),
'h':(326,336,167,183,181),'i':(203,207,168,183,181),'l':(217,221,26,46,44),
'm':(183,198,35,46,44),'n':(115,124,200,212,210),'o':(166,176,34,46,44),
'p':(130,140,170,188,181),'r':(175,185,171,183,181),'s':(352,360,171,184,182),
't':(214,223,164,183,181),'u':(199,208,202,213,211),'y':(198,209,36,54,44),
'!':(311,315,28,46,44),',':(204,209,234,244,239)}
def clean(v,bl,allow):
    n,l,st,c=cv2.connectedComponentsWithStats((v>.28).astype(np.uint8))
    ids=sorted(range(1,n),key=lambda k:st[k,4],reverse=True)[:allow]
    v=v*cv2.dilate(np.isin(l,ids).astype(np.uint8),np.ones((3,3),np.uint8))
    yy,xx=np.where(v>.08)
    if len(xx):
        x0,x1=xx.min(),xx.max()+1;y0,y1=yy.min(),yy.max()+1
        return v[y0:y1,x0:x1],bl-y0
    return v,bl
g={}
for ch,(x0,x1,y0,y1,bl) in boxes.items():
    g[ch]=clean(np.clip((a[y0:y1,x0:x1]-.18)/.82,0,1),bl-y0,2 if ch in ('i','!') else 1)
for new,old in [('b','d'),('q','p')]:
    v,bl=g[old];g[new]=(v[:,::-1].copy(),bl)
def stroke(w,h,paths,baseline,thickness=2.4):
    scale=4;im=Image.new('L',(w*scale,h*scale),0);d=ImageDraw.Draw(im)
    for pts in paths:
        xy=[(round(x*scale),round(y*scale)) for x,y in pts]
        d.line(xy,fill=255,width=round(thickness*scale),joint='curve')
        rad=thickness*scale/2
        for x,y in [xy[0],xy[-1]]:d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=255)
    return np.asarray(im.resize((w,h),Image.Resampling.LANCZOS))/255,baseline
g['A']=stroke(15,18,[[(2,15),(7,2),(13,15)],[(4.4,10),(10.5,10)]],16)
g['J']=stroke(12,18,[[(9,2),(9,12),(7,15),(3,15),(1.8,12)]],16)
g['Y']=stroke(14,18,[[(2,2),(7,9),(12,2)],[(7,9),(7,15)]],16)
g['j']=stroke(7,18,[[(4,1),(4,1.1)],[(4,5),(4,13),(3,16),(1.4,16)]],12,2.2)
for ch,new in [('a','á'),('o','ó')]:
    v,bl=g[ch];b=np.zeros((v.shape[0]+5,max(v.shape[1],6)),float);b[5:,:v.shape[1]]=v
    m,_=stroke(6,5,[[(2,3),(4,1)]],4,1.8);x=max(0,(b.shape[1]-6)//2)
    b[:5,x:x+6]=np.maximum(b[:5,x:x+6],m);g[new]=(b,bl+5)
v,bl=g['!'];g['¡']=(v[::-1].copy(),v.shape[0]-bl+11)
g['.']=stroke(4,4,[[(1.5,1.5),(1.5,1.6)]],3,2.4)
diff=np.max(np.abs(J.astype(float)-E.astype(float)),axis=2)
def masks(a,rects):
    out=np.zeros(a.shape,np.uint8)
    for x0,y0,x1,y1 in rects:
        out[y0:y1,x0:x1]=((a[y0:y1,x0:x1]>.36)&(diff[y0:y1,x0:x1]>14)).astype(np.uint8)
    return cv2.dilate(out,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype(bool)
mj=masks(ja,[(153,27,324,50),(112,176,365,195),(131,198,346,218),(120,219,365,241)])
me=masks(a,[(153,25,317,54),(100,163,406,189),(104,190,386,220),(162,217,324,246)])
base=J.copy();base[mj&~me]=E[mj&~me]
base=cv2.inpaint(base,((mj&me)*255).astype(np.uint8),3,cv2.INPAINT_TELEA)
lines=["A los que están ante la pantalla","Jueguen con la habitación iluminada","y más lejos de la pantalla que yo.","¡Y ahora, a jugar!"]
def line(s):
    widths=[5 if ch==' ' else g[ch][0].shape[1]+1 for ch in s]
    m=np.zeros((36,sum(widths)),float);x=0
    for ch,w in zip(s,widths):
        if ch!=' ':
            v,bl=g[ch];y=22-bl;m[y:y+v.shape[0],x:x+v.shape[1]]=np.maximum(m[y:y+v.shape[0],x:x+v.shape[1]],v)
        x+=w
    return m
mask=np.zeros((272,480),np.float32)
for s,bl in zip(lines,[45,184,212,238]):
    m=line(s);y=bl-22;x=(480-m.shape[1])//2
    mask[y:y+m.shape[0],x:x+m.shape[1]]=np.maximum(mask[y:y+m.shape[0],x:x+m.shape[1]],m)
outline=cv2.dilate(mask,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
shadow=cv2.GaussianBlur(outline,(7,7),1.35)*.65
def blend(a,c,alpha): return a*(1-alpha[:,:,None])+np.array(c)[None,None,:]*alpha[:,:,None]
result=blend(base.astype(float),(42,28,25),shadow)
result=blend(result,(55,39,37),outline*.85)
result=np.uint8(np.clip(blend(result,(245,232,235),mask),0,255))
Image.fromarray(result).save(out/"MOV00_advertencia_ES_previa.png")
vf=np.frombuffer(run(["-i",str(jp),"-t","5.8","-vf","fps=30000/1001","-f","rawvideo","-pix_fmt","rgb24","-"]),np.uint8).reshape(-1,272,480,3)
stable=J[65:150,75:100].astype(float).mean()
ratios=np.clip(vf[:,65:150,75:100,:].mean(axis=(1,2,3))/stable,0,1.05)
delta=result.astype(np.int16)-J.astype(np.int16)
frames=np.clip(vf.astype(np.float32)+ratios[:,None,None,None]*delta[None,:,:,:],0,255).astype(np.uint8)
frames[167:]=vf[167:]
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","480x272","-r","30000/1001","-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",str(out/"MOV00_advertencia_ES_previa.mp4")],input=frames.tobytes(),check=True)
