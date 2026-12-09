import argparse,hashlib,struct,json,zlib,base64
from pathlib import Path
import numpy as np
from PIL import Image
def sha(x):return hashlib.sha256(x).hexdigest()
def member(path,offset,n,expected):
    with open(path,'rb') as f:f.seek(offset);raw=f.read(n)
    if sha(raw)!=expected:raise ValueError('member hash mismatch')
    return raw
def unpack(raw,w,h):
    a=np.frombuffer(raw,np.uint8).reshape(h//8,w//32,8,16).transpose(0,2,1,3).reshape(h,w//2)
    v=np.empty((h,w),np.uint8);v[:,::2]=a&15;v[:,1::2]=a>>4
    return v
def pack(v):
    h,w=v.shape;a=v[:,::2]|v[:,1::2]<<4
    return a.reshape(h//8,8,w//32,16).transpose(0,2,1,3).tobytes()
def main(jp,en,out):
    out.mkdir(exist_ok=True,parents=True)
    j=member(jp,610416640,396672,'dbb667917ce652a043b2e36035014400cd9037b8ad40abbbd6e88b5183614bc2')
    e=member(en,442411008,331152,'7210c9a81a6e5c2a142f30229b3b02bc62ee14abf5eb71c6c1cf2c2bcf1aa8eb')
    old=j[265600:];eng=e[265616:]
    ji=unpack(old,512,512);ei=unpack(eng,512,256)
    assert pack(ji)==old and pack(ei)==eng
    pal=np.frombuffer(j[264576:264640],np.uint8).reshape(16,4)
    lut=np.array([0,1,2,3,5,6,7,8,9,10,11,12,13,14,15,15],np.uint8)
    coords={'A':(1,7,26),'a':(1,35,49),'l':(0,349,355),'w':(0,292,312),'e':(0,258,274),'s':(2,329,341),'o':(0,315,331),'r':(0,334,346),'d':(0,358,376),'f':(5,416,429),'i':(1,266,270),'t':(0,221,237),'h':(0,240,255),'v':(1,303,315),'c':(1,321,334),'u':(2,70,84),'n':(2,56,69),'m':(2,85,105),'b':(5,322,336),'p':(6,126,139),'y':(6,165,177),'k':(6,315,327),'x':(2,405,418),'g':(3,463,477),',':(5,107,112),'.':(0,397,402),'T':(0,110,130),'N':(0,181,199)}
    coords.update({'l':(1,30,35),'w':(1,50,67),'e':(2,37,50),'o':(1,135,148),'r':(1,149,159),'d':(1,165,180),'t':(3,44,57),'h':(3,58,71),'.':(1,500,504),'T':(2,4,22)})
    rows=[(3,30),(29,55),(65,94),(103,134),(144,168),(181,210),(222,251)]
    bases=[25,50,85,124,163,202,241]
    def crop(r,x0,x1):
        y0,y1=rows[r];a=ei[y0:y1,x0-2:x1+2].copy()
        for side in (a[:,:2],a[:,-2:]):side[side>=7]=0
        v=np.zeros((36,a.shape[1]),np.uint8);top=24+y0-bases[r];v[top:top+len(a)]=lut[a]
        return v
    glyph={c:crop(*p) for c,p in coords.items()}
    glyph['m'][:,-3:]=0
    def ink(g):
        yy,xx=np.where(g>=8)
        return g[max(0,yy.min()-1):yy.max()+2,max(0,xx.min()-1):xx.max()+2]
    def resized(g,w,h):return np.asarray(Image.fromarray(g).resize((w,h),Image.Resampling.NEAREST)).copy()
    def blank(w):return np.zeros((36,w),np.uint8)
    def stamp(dst,g,x,y):dst[y:y+g.shape[0],x:x+g.shape[1]]=np.maximum(dst[y:y+g.shape[0],x:x+g.shape[1]],g)
    stem=ink(glyph['l']);bar=ink(glyph['T'])[:6,:]
    E=blank(18);stamp(E,resized(stem,5,19),1,6)
    for y,w in [(6,16),(13,13),(20,16)]:stamp(E,resized(bar,w,5),1,y)
    glyph['E']=E
    bowl=ink(glyph['o'])
    U=blank(18);stamp(U,resized(bowl[bowl.shape[0]//2:,:],18,9),0,16)
    stamp(U,resized(stem,5,15),0,5);stamp(U,resized(stem,5,15),13,5);glyph['U']=U
    Y=blank(18);stamp(Y,resized(ink(glyph['v']),18,12),0,5);stamp(Y,resized(stem,6,11),6,14);glyph['Y']=Y
    glyph['q']=glyph['p'][:,::-1].copy()
    diag=ink(glyph['x']).copy();hh,ww=diag.shape
    for yy in range(hh):
        for xx in range(ww):
            if abs(xx-(ww-1)*(1-yy/max(1,hh-1)))>3:diag[yy,xx]=0
    z=blank(15);stamp(z,resized(diag,15,15),0,10);stamp(z,resized(bar,15,4),0,10);stamp(z,resized(bar,15,4),0,21);glyph['z']=z
    accent=resized(diag,6,5)
    for c,ac in zip('aeiou','áéíóú'):
        a=glyph[c].copy()
        if c=='i':a[:12]=0
        yy,xx=np.where(a>=8);top=int(yy.min())
        if a.shape[1]<6:a=np.pad(a,((0,0),(1,1)))
        stamp(a,accent,(a.shape[1]-6)//2,max(0,top-6));glyph[ac]=a
    lines=["El mundo demoníaco…","Un mundo maligno que se extiende por el universo.","Una tierra donde seres siniestros viven","a merced de sus instintos, sin orden ni ley…","En manos de poderosos llamados reyes demonio,","se suceden el dominio, la ruina, el renacer y la división.","El mundo demoníaco, con miles y miles de reinos,","sumía al universo en un caos sin fin.","Y ahora, una vez más,","otro mundo estaba a punto de ser engullido","por las tinieblas del mundo demoníaco…"]
    boxes=[(128,2,256,27),(0,32,512,26),(0,67,512,26),(0,102,512,26),(0,129,512,27),(0,165,512,26),(0,200,512,26),(0,235,512,26),(0,273,512,24),(0,308,512,25),(0,342,512,26)]
    def line_pixels(t):
        a=np.zeros((36,2048),np.uint8);pos=0
        for c in t.replace('…','...'):
            if c==' ':pos+=5;continue
            g=glyph[c];stamp(a,g,pos,0);pos+=g.shape[1]-3
        a=a[:,:pos+3];yy,xx=np.where(a>0)
        return a[yy.min():yy.max()+1,xx.min():xx.max()+1]
    new=ji.copy();mask=np.zeros_like(ji,bool);qa=[]
    p=pal.astype(np.float32);prem=np.c_[p[:,:3]*p[:,3:]/255,p[:,3]]
    scale=min(1.0, min(490/line_pixels(t).shape[1] for t in lines[1:]))
    for t,(x,y,w,h) in zip(lines,boxes):
        a=line_pixels(t);oldh,oldw=a.shape;s=min(scale,(w-8)/oldw);tw=round(oldw*s);th=round(oldh*s)
        if th>h:th=h
        if tw!=oldw or th!=oldh:
            rgba=prem[a];pix=np.stack([np.asarray(Image.fromarray(rgba[:,:,i]).resize((tw,th),Image.Resampling.LANCZOS)) for i in range(4)],axis=-1)
            a=np.argmin(((pix[:,:,None,:]-prem[None,None,:,:])**2).sum(-1),axis=-1).astype(np.uint8)
        assert a.shape[0]<=h and a.shape[1]<=w
        mask[y:y+h,x:x+w]=True;new[y:y+h,x:x+w]=0
        py=y+(h-a.shape[0])//2;px=x+(w-a.shape[1])//2;new[py:py+a.shape[0],px:px+a.shape[1]]=a
        qa.append(dict(text=t,width_before=oldw,width_after=a.shape[1],height_before=oldh,height_after=a.shape[0],horizontal_scale=round(tw/oldw,4)))
    assert np.array_equal(new[~mask],ji[~mask])
    dest=pack(new);assert len(dest)==len(old) and np.array_equal(unpack(dest,512,512),new)
    assert sha(dest)=='0dab0512f1d4e460e6684fb6bcf57603d0a0ebdf3a7a3aad76cf53619a8b3e81'
    delta=bytes(a^b for a,b in zip(old,dest));assert bytes(a^b for a,b in zip(dest,delta))==old
    rec=dict(name='anm7101.dat/block1/plane0',offset=610682240,size=len(old),sha256_original=sha(old),sha256_modified=sha(dest),changed_bytes=sum(x!=0 for x in delta),xor_zlib_base64=base64.b64encode(zlib.compress(delta,9)).decode())
    m=dict(format='D2-CHAPTER-1',original_sha256='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55',records=[rec])
    (out/'intro_native_overlay.json').write_text(json.dumps(m,indent=2)+'\n')
    Image.fromarray(pal[new]).save(out/'prologo_ES_nativo.png')
    (out/'QA.json').write_text(json.dumps(dict(plane_sha256=sha(dest),changed_bytes=rec['changed_bytes'],lines=qa,member_sha256=sha(j[:265600]+dest)),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('jp',type=Path);a.add_argument('en',type=Path);a.add_argument('out',type=Path);v=a.parse_args();main(v.jp,v.en,v.out)
