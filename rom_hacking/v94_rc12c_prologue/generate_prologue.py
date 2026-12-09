#!/usr/bin/env python3
"""RC12C: reconstruct indexed prologue texture from owned JP/EN ISO members.
Requires NumPy, SciPy, Pillow. No external font for the game texture."""
import argparse,hashlib,json,zlib,base64
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

def sha(x):return hashlib.sha256(x).hexdigest()
def member(path,o,n,h):
    with path.open('rb') as f:f.seek(o);b=f.read(n)
    if sha(b)!=h:raise ValueError('member hash mismatch')
    return b
def unpack(raw,w,h):
    a=np.frombuffer(raw,np.uint8).reshape(h//8,w//32,8,16).transpose(0,2,1,3).reshape(h,w//2)
    v=np.empty((h,w),np.uint8);v[:,::2]=a&15;v[:,1::2]=a>>4
    return v
def pack(v):
    h,w=v.shape;a=v[:,::2]|v[:,1::2]<<4
    return a.reshape(h//8,8,w//32,16).transpose(0,2,1,3).tobytes()
def main(jp,en,out):
    j=member(jp,610416640,396672,'dbb667917ce652a043b2e36035014400cd9037b8ad40abbbd6e88b5183614bc2')
    e=member(en,442411008,331152,'7210c9a81a6e5c2a142f30229b3b02bc62ee14abf5eb71c6c1cf2c2bcf1aa8eb')
    old=j[265600:];ji=unpack(old,512,512);ei=unpack(e[265616:],512,256)
    jp_pal=np.frombuffer(j[264576:264640],np.uint8).reshape(16,4)
    ep=np.frombuffer(e[264592:264656],np.uint8).reshape(16,4)
    assert pack(ji)==old and pack(ei)==e[265616:]
    rows=[(3,30),(30,56),(65,95),(103,135),(144,170),(181,211),(222,252)]
    bases=[26,51,86,125,164,203,242]
    coords={'a':(1,35,49),'b':(5,322,336),'c':(1,321,334),'d':(1,165,180),'e':(2,119,133),'f':(5,415,429),'g':(3,464,478),'h':(3,58,71),'i':(1,199,203),'k':(6,314,328),'l':(1,30,34),'m':(1,385,405),'n':(2,56,70),'o':(5,235,249),'p':(6,126,139),'r':(2,134,145),'s':(2,329,342),'t':(3,43,57),'u':(2,70,85),'v':(1,302,315),'w':(1,117,134),'x':(2,405,419),'y':(6,165,178),',':(5,106,112),'.':(1,500,504),'A':(1,7,26),'T':(2,4,23),'N':(2,181,199),'O':(4,335,351)}
    def extract_glyph(r,x0,x1):
        y0,y1=rows[r];a=ei[y0:y1];fg=a>=7
        _,nearest=distance_transform_edt(~fg,return_indices=True)
        own=(nearest[1]>=x0)&(nearest[1]<x1)
        g=np.where(own,a,0);canvas=np.zeros((36,x1-x0+8),np.uint8)
        sx=max(0,x0-4);ex=min(512,x1+4);top=24+y0-bases[r]
        canvas[top:top+len(g),sx-(x0-4):ex-(x0-4)]=g[:,sx:ex]
        return canvas
    glyph={c:extract_glyph(*v) for c,v in coords.items()}
    S=8
    def stroke_mask(paths,w=28,h=36):
        im=Image.new('L',(w*S,h*S));d=ImageDraw.Draw(im)
        for pts,th in paths:
            pts=[(round((x+0.5)*S),round((y+0.5)*S)) for x,y in pts];width=round(th*S)
            d.line(pts,fill=255,width=width,joint='curve')
            r=width/2
            for x,y in [pts[0],pts[-1]]:
                d.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),fill=255)
        return np.asarray(im.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)/255
    def style_mask(coverage):
        core=coverage>=.32;dist=distance_transform_edt(~core)
        result=np.zeros(core.shape,np.uint8)
        result[(dist<=3.5)&(dist>0)]=1
        result[(dist<=3.16)&(dist>0)]=2
        result[(dist<=3.01)&(dist>0)]=3
        result[(dist<=2.84)&(dist>0)]=5
        result[(dist<=2.24)&(dist>0)]=6
        fg=np.clip(np.rint(6+9*coverage),6,15).astype(np.uint8)
        return np.maximum(result,np.where(coverage>=.055,fg,0).astype(np.uint8))
    glyph['q']=glyph['p'][:,::-1].copy()
    glyph['z']=style_mask(stroke_mask([([(5,13),(14.5,13),(5,22),(15,22)],3.8)],w=21))
    glyph['E']=style_mask(stroke_mask([([(5.5,9),(5,22)],4.2), ([(5.5,9),(17,9)],4), ([(5.2,15),(14.5,15)],3.8), ([(5,22),(17,22)],4)],w=23))
    glyph['U']=style_mask(stroke_mask([([(5.5,9),(5,16),(5.5,19.5),(7.5,21.5),(10.5,22),(13.5,21.4),(15.5,19.5),(16.2,16),(16,9)],4)],w=23))
    glyph['Y']=style_mask(stroke_mask([([(5,9),(11,16),(17,9)],4.1), ([(11,16),(11,22)],4)],w=23))
    glyph['j']=style_mask(stroke_mask([([(10,13),(10,24),(9,26),(7,27),(5,27)],3.6), ([(10,7),(10,7.25)],3.5)],w=16))
    for c,ac in zip('aeiou','áéíóú'):
        g=glyph[c].copy()
        if c=='i':g[:10]=0
        if g.shape[1]<15:g=np.pad(g,((0,0),((15-g.shape[1])//2,(15-g.shape[1]+1)//2)))
        yy,xx=np.where(g>=7);cx=(xx.min()+xx.max())/2;top=yy.min()
        accent=style_mask(stroke_mask([([(cx-1.7,top-3.0),(cx+2.0,top-6.1)],2.6)],w=g.shape[1]))
        glyph[ac]=np.maximum(g,accent)
    boxes=[(128,2,256,27),(0,32,512,26),(0,67,512,26),(0,102,512,26),(0,129,512,27),(0,165,512,26),(0,200,512,26),(0,235,512,26),(0,273,512,24),(0,308,512,25),(0,342,512,26)]
    lines=["El mundo demoníaco…","Un mundo maligno que se extiende por el universo.","Una tierra donde seres siniestros viven","a merced de sus instintos, sin orden ni ley…","En manos de poderosos llamados reyes demonio,","se suceden el dominio, la ruina, el renacer y la división.","El mundo demoníaco, con miles y miles de reinos,","sumía al universo en un caos sin fin.","Y ahora, una vez más,","otro mundo estaba a punto de ser engullido","por las tinieblas del mundo demoníaco…"]
    def bounds(a,th=7):
        y,x=np.where(a>=th);return x.min(),y.min(),x.max()+1,y.max()+1
    def render_line(text,space=8,tracking=1):
        a=np.zeros((36,1400),np.uint8);pos=4
        for c in text.replace('…','...'):
            if c==' ':pos+=space;continue
            g=glyph[c];x0,y0,x1,y1=bounds(g);x=pos-x0
            if x<0:raise ValueError(x)
            a[:,x:x+g.shape[1]]=np.maximum(a[:,x:x+g.shape[1]],g)
            pos+=x1-x0+tracking
        yy,xx=np.where(a>0)
        return a[:,max(0,xx.min()):xx.max()+1]
    def scale_rgba(a,s):
        p=ep.astype(np.float32);prem=np.c_[p[:,:3]*p[:,3:]/255,p[:,3]]
        data=prem[a];w=round(a.shape[1]*s);h=round(a.shape[0]*s)
        pix=np.stack([np.asarray(Image.fromarray(data[:,:,i]).resize((w,h),Image.Resampling.LANCZOS)) for i in range(4)],axis=-1)
        p=jp_pal.astype(np.float32);pm=np.c_[p[:,:3]*p[:,3:]/255,p[:,3]]
        return np.argmin(((pix[:,:,None,:]-pm[None,None,:,:])**2).sum(-1),axis=-1).astype(np.uint8)
    a=[render_line(t) for t in lines];scale=min(490/v.shape[1] for v in a[1:]);ts=min(248/a[0].shape[1],0.92)
    new=ji.copy();mask=np.zeros_like(ji,bool);metrics=[]
    for i,(v,(x,y,w,h)) in enumerate(zip(a,boxes)):
        s=ts if i==0 else scale
        rr=scale_rgba(v,s);yy,xx=np.where(rr>0)
        py=round(y+(h-25*s)/2-4*s);px=x+(w-rr.shape[1])//2
        yy0,yy1=yy.min(),yy.max()+1;py=max(y-yy0,min(py,y+h-yy1))
        assert yy1-yy0<=h and py+yy0>=y and py+yy1<=y+h
        assert px>=x and px+rr.shape[1]<=x+w
        mask[y:y+h,x:x+w]=True;new[y:y+h,x:x+w]=0
        new[py+yy0:py+yy1,px:px+rr.shape[1]]=rr[yy0:yy1]
        metrics.append((i+1,round(s,4),rr.shape[1],int(yy1-yy0)))
    assert np.array_equal(new[~mask],ji[~mask])
    dest=pack(new);assert len(dest)==131072 and np.array_equal(unpack(dest,512,512),new)
    assert sha(dest)=='0083a0bcfdb322202caad92b2b9d120f3cebcd3c582a77861ab12372d56a159f'
    delta=bytes(x^y for x,y in zip(old,dest));assert bytes(x^y for x,y in zip(dest,delta))==old
    rec=dict(name="anm7101.dat/block1/plane0",offset=610682240,size=len(old),sha256_original=sha(old),sha256_modified=sha(dest),changed_bytes=sum(x!=0 for x in delta),xor_zlib_base64=base64.b64encode(zlib.compress(delta,9)).decode())
    manifest=dict(format="D2-CHAPTER-1",original_sha256="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55",records=[rec])
    out.mkdir(exist_ok=True,parents=True)
    (out/'intro_native_overlay.json').write_text(json.dumps(manifest,indent=2)+'\n')
    Image.fromarray(jp_pal[new]).save(out/'prologo_ES_nativo.png')
    qa=dict(plane_sha256=sha(dest),member_sha256=sha(j[:265600]+dest),changed_bytes=rec['changed_bytes'],changed_indices=int(np.count_nonzero(ji!=new)),manifest_sha256=sha((out/'intro_native_overlay.json').read_bytes()),scale_body=scale,scale_title=ts,metrics=metrics,rectangles_unchanged_outside=True,roundtrip=True,iso_written=False,ppsspp=False)
    (out/'QA.json').write_text(json.dumps(qa,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('jp',type=Path);p.add_argument('en',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.jp,a.en,a.out)
