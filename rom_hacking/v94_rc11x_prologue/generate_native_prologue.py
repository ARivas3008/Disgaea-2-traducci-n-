#!/usr/bin/env python3
"""Native prologue donor glyph reconstruction. Inputs: original JP and EN ISO."""
import argparse,base64,hashlib,json,zlib,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools/anm'))
from extraer_atlas import blocks,extract,indices,repack
def sha(b):return hashlib.sha256(b).hexdigest()
def member(path,off,size,expected):
    with path.open('rb') as f:
        f.seek(off);a=f.read(size)
    if sha(a)!=expected:raise ValueError('Member hash mismatch')
    return a
def main(jp,en,out):
    out.mkdir(parents=True,exist_ok=True)
    raw=member(jp,610416640,396672,'dbb667917ce652a043b2e36035014400cd9037b8ad40abbbd6e88b5183614bc2')
    eraw=member(en,442411008,331152,'7210c9a81a6e5c2a142f30229b3b02bc62ee14abf5eb71c6c1cf2c2bcf1aa8eb')
    def plane(raw,height):
        k,p,b=list(blocks(raw))[1];ps,ts=extract(b)
        o,w,h,bits,sw,old=ts[0]
        assert (w,h,bits,sw)==(512,height,4,1)
        ix=indices(old,w,h,bits,sw)
        assert repack(ix,bits,sw)==old
        return old,ix,np.frombuffer(ps[0][1],np.uint8).reshape(-1,4)
    old,ji,pal=plane(raw,512);_,ei,_=plane(eraw,256)
    rowbase={1:50,2:85,3:124,4:163,5:202,6:241}
    rowrange={1:(31,54),2:(67,93),3:(105,132),4:(145,167),5:(182,209),6:(223,250)}
    coords={'A':(1,8,25),'a':(1,35,49),'l':(1,30,34),'w':(1,50,67),'e':(2,37,50),'s':(2,329,341),'o':(1,135,148),'r':(1,149,159),'d':(1,165,180),'f':(5,416,429),'i':(1,266,270),'t':(3,44,57),'h':(3,58,71),'v':(1,303,315),'c':(1,321,334),'u':(2,70,84),'n':(2,56,69),'m':(2,85,105),'b':(5,322,336),'p':(6,126,139),'y':(6,165,177),'k':(6,315,327),'x':(2,405,418),'g':(3,463,477),',':(5,107,112),'.':(1,500,504),'T':(2,5,23),'N':(2,181,197)}
    def getglyph(row,x0,x1):
        y0,y1=rowrange[row];base=rowbase[row]
        g=ei[y0:y1,x0:x1].copy();g[g<7]=0
        g=np.array([0,1,2,3,4,6,7,8,9,10,11,12,13,14,15,15],np.uint8)[g]
        a=np.zeros((34,g.shape[1]),np.uint8);top=23+y0-base
        a[top:top+len(g)]=g
        return a
    glyph={c:getglyph(*v) for c,v in coords.items()}
    glyph['m'][:,-1]=0
    def ink(g):
        yy,xx=np.where(g>0)
        return g[yy.min():yy.max()+1,xx.min():xx.max()+1]
    def resized(g,w,h):return np.asarray(Image.fromarray(g).resize((w,h),Image.Resampling.NEAREST)).copy()
    def stamp(dst,g,x,y):dst[y:y+g.shape[0],x:x+g.shape[1]]=np.maximum(dst[y:y+g.shape[0],x:x+g.shape[1]],g)
    def blank(w):return np.zeros((34,w),np.uint8)
    stem=ink(glyph['l']);bar=ink(glyph['T'])[:4,:]
    E=blank(14);stamp(E,resized(stem,4,16),0,8)
    for y,w in [(8,14),(14,11),(20,14)]:stamp(E,resized(bar,w,4),0,y)
    glyph['E']=E
    bowl=ink(getglyph(4,336,351))
    U=blank(15);stamp(U,resized(bowl[bowl.shape[0]//2:,:],15,8),0,16)
    stamp(U,resized(stem,4,12),0,8);stamp(U,resized(stem,4,12),11,8);glyph['U']=U
    Y=blank(15);stamp(Y,resized(ink(glyph['v']),15,10),0,8);stamp(Y,resized(stem,4,9),5,15);glyph['Y']=Y
    glyph['q']=glyph['p'][:,::-1].copy()
    diag=ink(glyph['x']).copy();hh,ww=diag.shape
    for yy in range(hh):
        for x in range(ww):
            if abs(x-(ww-1)*(1-yy/(hh-1)))>3:diag[yy,x]=0
    z=blank(13);stamp(z,resized(diag,13,12),0,12);stamp(z,resized(bar,13,3),0,12);stamp(z,resized(bar,13,3),0,21);glyph['z']=z
    accent=resized(diag,5,4)
    for c in 'aeiou':
        a=glyph[c].copy()
        if c=='i':a[:12]=0
        yy,xx=np.where(a>0);top=int(yy.min());x=(a.shape[1]-5)//2
        if x<0:a=np.pad(a,((0,0),(1,1)));x=(a.shape[1]-5)//2
        stamp(a,accent,x,max(0,top-5));glyph[dict(zip('aeiou','áéíóú'))[c]]=a
    lines=["El mundo demoníaco…","Un mundo maligno que se extiende por el universo.","Una tierra donde seres siniestros viven","a merced de sus instintos, sin orden ni ley…","En manos de poderosos llamados reyes demonio,","se suceden el dominio, la ruina, el renacer y la división.","El mundo demoníaco, con miles y miles de reinos,","sumía al universo en un caos sin fin.","Y ahora, una vez más,","otro mundo estaba a punto de ser engullido","por las tinieblas del mundo demoníaco…"]
    boxes=[(128,2,256,27),(0,32,512,26),(0,67,512,26),(0,102,512,26),(0,129,512,27),(0,165,512,26),(0,200,512,26),(0,235,512,26),(0,273,512,24),(0,308,512,25),(0,342,512,26)]
    def line_pixels(t):
        chunks=[]
        for c in t.replace('…','...'):
            if c==' ':chunks.append(np.zeros((34,5),np.uint8));continue
            chunks.append(glyph[c]);chunks.append(np.zeros((34,1),np.uint8))
        a=np.concatenate(chunks,axis=1);yy,xx=np.where(a>0)
        return a[:,xx.min():xx.max()+1]
    scale=min(min(w-8,478)/line_pixels(t).shape[1] for t,(_,_,w,_) in zip(lines,boxes))
    new=ji.copy();mask=np.zeros_like(ji,bool)
    for t,(x,y,w,h) in zip(lines,boxes):
        a=line_pixels(t)
        a=np.asarray(Image.fromarray((a.astype(np.float32)/15*255).astype(np.uint8)).resize((round(a.shape[1]*scale),round(a.shape[0]*scale)),Image.Resampling.LANCZOS))
        foreground=np.where(a>=70,np.clip(np.rint(a/255*15),8,15),0).astype(np.uint8)
        yy,xx=np.where(foreground>0);fg=foreground[yy.min():yy.max()+1,xx.min():xx.max()+1]
        fg=np.pad(fg,2)
        shadow=np.asarray(Image.fromarray((fg>0).astype(np.uint8)*255).filter(ImageFilter.MaxFilter(5)))
        near=np.asarray(Image.fromarray((fg>0).astype(np.uint8)*255).filter(ImageFilter.MaxFilter(3)))
        g=np.where(shadow>0,2,0).astype(np.uint8);g[near>0]=6;g[fg>0]=fg[fg>0]
        assert g.shape[0]<=h and g.shape[1]<=w
        mask[y:y+h,x:x+w]=True;new[y:y+h,x:x+w]=0
        px=x+(w-g.shape[1])//2;py=y+(h-g.shape[0])//2
        new[py:py+g.shape[0],px:px+g.shape[1]]=g
    assert np.array_equal(new[~mask],ji[~mask])
    packed=repack(new,4,1)
    assert len(packed)==len(old)==131072 and np.array_equal(indices(packed,512,512,4,1),new)
    assert sha(packed)=='98d71cbcbc7eb4b5e72f3992b41b63d34288020afa734d2734677989bc572770'
    d=bytes(a^b for a,b in zip(old,packed))
    rec=dict(name='anm7101.dat/block1/plane0',offset=610682240,size=len(old),sha256_original=sha(old),sha256_modified=sha(packed),changed_bytes=sum(a!=0 for a in d),xor_zlib_base64=base64.b64encode(zlib.compress(d,9)).decode())
    manifest=dict(format='D2-CHAPTER-1',original_sha256='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55',records=[rec])
    (out/'intro_native_overlay.json').write_text(json.dumps(manifest,indent=2)+'\n')
    Image.fromarray(pal[new]).save(out/'prologo_ES_nativo.png')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('jp',type=Path);p.add_argument('en',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.jp,a.en,a.out)
