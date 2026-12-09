#!/usr/bin/env python3
"""RC12D native prologue: original ISO and extracted PNG donor atlases."""
import argparse, hashlib, json, zlib, base64
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
def sha(b):return hashlib.sha256(b).hexdigest()
def mem(path,o,n):
    with path.open('rb') as f:f.seek(o);return f.read(n)
def unpack(raw,w,h):
    a=np.frombuffer(raw,np.uint8).reshape(h//8,w//32,8,16).transpose(0,2,1,3).reshape(h,w//2)
    v=np.empty((h,w),np.uint8);v[:,::2]=a&15;v[:,1::2]=a>>4
    return v
def pack(v):
    h,w=v.shape;a=v[:,::2]|v[:,1::2]<<4
    return a.reshape(h//8,8,w//32,16).transpose(0,2,1,3).tobytes()
def main(jp,en,upper_png,letter_png,out):
    j=mem(jp,610416640,396672);e=mem(en,442411008,331152)
    assert sha(j)=='dbb667917ce652a043b2e36035014400cd9037b8ad40abbbd6e88b5183614bc2'
    assert sha(e)=='7210c9a81a6e5c2a142f30229b3b02bc62ee14abf5eb71c6c1cf2c2bcf1aa8eb'
    assert sha(upper_png.read_bytes())=='5d410c25d00460205029311278f3c611de1cce22ba5c1cd8bf146467cbaeb852'
    assert sha(letter_png.read_bytes())=='78d727a696a1df8daf8f06880ffbb7312ba5f671a5800f341dfa58d9cb167e8c'
    upper=np.array(Image.open(upper_png).convert('RGBA'))
    letter=np.array(Image.open(letter_png).convert('RGBA'))
    ji=unpack(j[265600:],512,512);ei=unpack(e[265616:],512,256)
    jp_pal=np.frombuffer(j[264576:264640],np.uint8).reshape(16,4)
    ep=np.frombuffer(e[264592:264656],np.uint8).reshape(16,4)
    rows=[(3,30),(30,57),(65,95),(103,136),(144,171),(181,212),(222,253)]
    coords={'a':(5,117,131),'b':(5,322,335),'c':(6,242,255),'d':(6,273,287),'e':(6,151,164),'f':(5,416,429),'g':(3,464,477),'h':(3,58,71),'i':(5,285,289),'k':(6,315,327),'l':(1,30,34),'m':(3,231,250),'n':(5,132,145),'o':(5,235,249),'p':(6,126,139),'r':(6,140,150),'s':(6,214,226),'t':(6,182,195),'u':(6,228,241),'v':(1,303,315),'w':(5,217,234),'x':(2,405,418),'y':(6,165,177),',':(5,107,112),'.':(4,450,454)}
    bases=[26,51,86,125,164,203,242]
    def bounds(a,t=7):
        y,x=np.where(a>=t);return int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)
    def halo(fg):
        d=distance_transform_edt(~fg)
        v=np.zeros(fg.shape,np.uint8)
        for dist,idx in [(3.61,1),(3.17,2),(3.01,3),(2.84,4),(2.25,6)]:v[(d<=dist)&(~fg)]=idx
        return v
    def extract_glyph(r,x0,x1):
        y0,y1=rows[r];a=ei[y0:y1];fg=a>=12
        _,nearest=distance_transform_edt(~fg,return_indices=True)
        own=(nearest[1]>=x0)&(nearest[1]<x1)
        g=np.where(own,a,0);canvas=np.zeros((40,x1-x0+12),np.uint8)
        sx=max(0,x0-6);ex=min(512,x1+6);top=26+y0-bases[r]
        canvas[top:top+len(g),sx-(x0-6):ex-(x0-6)]=g[:,sx:ex]
        core=canvas>=7
        h=halo(core)
        canvas=np.where(core,canvas,np.maximum(canvas,h)).astype(np.uint8)
        assert not np.any(canvas[:,[0,-1]]>=7)
        return canvas
    glyph={c:extract_glyph(*v) for c,v in coords.items()}
    def crop_cov(a):
        c=(a[:,:,:3].mean(2)/255)*(a[:,:,3]/255)
        c=np.clip((c-.27)/.63,0,1)
        yy,xx=np.where(c>.25)
        return c[yy.min():yy.max()+1,xx.min():xx.max()+1]
    def cov_resize(c,w,h,deslant=0,dilate=0):
        S=8
        m=np.asarray(Image.fromarray(c.astype(np.float32)).resize((w*S,h*S),Image.Resampling.BICUBIC)).clip(0,1)
        if deslant:
            yy,xx=np.indices(m.shape,dtype=float)
            m=map_coordinates(m,[yy,xx+deslant*(h*S/2-yy)],order=1,mode='constant',cval=0)
        if dilate:
            mask=m>.5
            sd=distance_transform_edt(mask)-distance_transform_edt(~mask)
            m=np.clip((sd+dilate*S+S*.25)/(S*.5),0,1)
        m=gaussian_filter(m,S*.22)
        return np.asarray(Image.fromarray(m.astype(np.float32)).resize((w,h),Image.Resampling.LANCZOS)).clip(0,1)
    def style_cov(c,base=26,desc=0):
        h,w=c.shape; a=np.zeros((40,w+12),np.float32);a[base+desc-h:base+desc,6:6+w]=c
        core=a>=.25
        b=halo(core)
        v=np.where(a>.035,np.clip(np.rint(6+9*a),6,15),0).astype(np.uint8)
        return np.maximum(b,v)
    uc={'E':(101,0,125,32),'U':(0,64,32,96),'Y':(106,64,134,96)}
    for c,(x0,y0,x1,y1) in uc.items():
        cov=crop_cov(upper[y0:y1,x0:x1])
        if c=='E':
            stem=np.where(cov[cov.shape[0]//3:cov.shape[0]//2]>.5)[1]
            if len(stem):cov=cov[:,max(0,int(np.percentile(stem,10))-1):]
        glyph[c]=style_cov(cov_resize(cov,{'E':13,'U':15,'Y':15}[c],16,dilate=.30 if c=='E' else .15))
    zc=crop_cov(letter[53:69,198:211])
    glyph['z']=style_cov(cov_resize(zc,12,12,deslant=.23,dilate=.20))
    glyph['q']=glyph['p'][:,::-1].copy()
    xg=glyph['x']; xx0,yy0,xx1,yy1=bounds(xg)
    ac=(xg[yy0:yy0+6,xx1-6:xx1].astype(float)-6).clip(0,9)/9
    ac=cov_resize(ac,5,4,dilate=0)
    for c,accc in zip('ai o'.replace(' ',''),'áíó'):
        g=glyph[c].copy()
        x0,y0,x1,y1=bounds(g)
        if c=='i':
            yy=np.flatnonzero((g>=7).any(1)); gaps=np.where(np.diff(yy)>1)[0]
            if len(gaps):
                cut=yy[gaps[0]]+1;g[:cut+1]=0
            x0,y0,x1,y1=bounds(g)
        ag=style_cov(ac,base=y0-2)
        w=max(g.shape[1],ag.shape[1])+4
        h=np.zeros((40,w),np.uint8);xo=(w-g.shape[1])//2;h[:,xo:xo+g.shape[1]]=g
        xcenter=xo+(x0+x1-1)/2
        ax=round(xcenter-(ag.shape[1]-1)/2);ax=max(0,min(w-ag.shape[1],ax))
        h[:,ax:ax+ag.shape[1]]=np.maximum(h[:,ax:ax+ag.shape[1]],ag)
        glyph[accc]=h
    u0=crop_cov(upper[64:96,0:32])
    def u_corrected(c):
        h,w=c.shape; yy,xx=np.indices(c.shape,dtype=float)
        factor=1+0.40*np.clip((yy/(h-1)-.35)/.5,0,1)
        return map_coordinates(c,[yy,(xx-(w-1)/2)/factor+(w-1)/2],order=1,mode='constant',cval=0)
    glyph['U']=style_cov(cov_resize(u_corrected(u0),15,16,dilate=.35))
    lines=["El mundo demoníaco…","Un mundo maligno que se extiende por el universo.","Una tierra donde seres siniestros viven","a merced de sus instintos, sin orden ni ley…","En manos de poderosos llamados reyes demonio,","se suceden el dominio, la ruina, el renacer y la división.","El mundo demoníaco, con miles y miles de reinos,","sumía al universo en un caos sin fin.","Y ahora, una vez más,","otro mundo estaba a punto de ser engullido","por las tinieblas del mundo demoníaco…"]
    boxes=[(128,2,256,27),(0,32,512,26),(0,67,512,26),(0,102,512,26),(0,129,512,27),(0,165,512,26),(0,200,512,26),(0,235,512,26),(0,273,512,24),(0,308,512,25),(0,342,512,26)]
    def render_line(t,space=8,tracking=1):
        a=np.zeros((40,1600),np.uint8);pos=12
        for c in t.replace('…','...'):
            if c==' ': pos+=space;continue
            g=glyph[c];x0,y0,x1,y1=bounds(g);x=pos-x0
            assert x>=0
            a[:,x:x+g.shape[1]]=np.maximum(a[:,x:x+g.shape[1]],g)
            pos+=x1-x0+tracking
        yy,xx=np.where(a>0)
        return a[:,xx.min():xx.max()+1]
    def convert_scale(a,sx,sy):
        prem=ep.astype(np.float32);prem=np.c_[prem[:,:3]*prem[:,3:]/255,prem[:,3]]
        data=prem[a];w=round(a.shape[1]*sx);h=round(a.shape[0]*sy)
        pix=np.stack([np.asarray(Image.fromarray(data[:,:,i]).resize((w,h),Image.Resampling.LANCZOS)) for i in range(4)],axis=-1)
        p=jp_pal.astype(np.float32);pm=np.c_[p[:,:3]*p[:,3:]/255,p[:,3]]
        return np.argmin(((pix[:,:,None,:]-pm[None,None,:,:])**2).sum(-1),axis=-1).astype(np.uint8)
    a=[render_line(t) for t in lines]
    scale=min(490/v.shape[1] for v in a[1:]); ts=min(248/a[0].shape[1],.94)
    new=ji.copy();mask=np.zeros_like(ji,bool);metrics=[]
    for i,(v,(x,y,w,h)) in enumerate(zip(a,boxes)):
        sx=ts if i==0 else scale; sy=ts if i==0 else .78
        rr=convert_scale(v,sx,sy); yy,xx=np.where(rr>0)
        r=rr[yy.min():yy.max()+1,:]
        py=y+(h-r.shape[0])//2;px=x+(w-r.shape[1])//2
        assert r.shape[0]<=h and r.shape[1]<=w
        mask[y:y+h,x:x+w]=True;new[y:y+h,x:x+w]=0
        new[py:py+r.shape[0],px:px+r.shape[1]]=r
        metrics.append((i+1,round(sx,5),sy,r.shape[1],r.shape[0]))
    assert pack(ji)==j[265600:] and pack(ei)==e[265616:]
    assert np.array_equal(new[~mask],ji[~mask])
    dest=pack(new);assert len(dest)==131072 and np.array_equal(unpack(dest,512,512),new)
    assert sha(dest)=='30e02999895c40a73de3807212bf1d3295758d8bc8a5e7feee73cf3a7924e4ca'
    delta=bytes(x^y for x,y in zip(j[265600:],dest))
    assert bytes(x^y for x,y in zip(dest,delta))==j[265600:]
    record=dict(name='anm7101.dat/block1/plane0',offset=610682240,size=len(dest),sha256_original=sha(j[265600:]),sha256_modified=sha(dest),changed_bytes=sum(x!=0 for x in delta),xor_zlib_base64=base64.b64encode(zlib.compress(delta,9)).decode())
    manifest=dict(format='D2-CHAPTER-1',original_sha256='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55',records=[record])
    out.mkdir(exist_ok=True,parents=True)
    (out/'intro_native_overlay.json').write_text(json.dumps(manifest,indent=2)+'\n')
    Image.fromarray(jp_pal[new]).save(out/'prologo_ES_nativo.png')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ['jp','en','upper_png','letter_png','out']:parser.add_argument(name,type=Path)
    a=parser.parse_args();main(a.jp,a.en,a.upper_png,a.letter_png,a.out)
