#!/usr/bin/env python3
"""A09G native indexed edits, applied only to locally supplied ISO images."""
import sys,struct,hashlib,mmap,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from scipy.ndimage import binary_dilation,binary_fill_holes,convolve
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'a09e'))
from native_b import decode,unsw,sw,nis
from audit_regressions import iso_files
H=lambda b:hashlib.sha256(b).hexdigest()
BASE='1008547269a1b3892bf4dcf1090c74c430ab105eb9caa3c60b48741e0d9ed46f'
NUM=0x171a34; N=32768
ROOT='/usr/share/fonts/opentype/urw-base35/'
# The 16-entry CLUT was matched to the actual emulator texture dump at every
# pixel. 1: translucent edge; 2: soft outline; 3: opaque dark; 15: white.
CLUT=np.array([[0,0,0,0],[41,41,41,74],[41,41,41,155],[41,41,41,255],[57,57,57,255],[74,74,82,255],[82,82,99,255],[99,99,115,255],[115,115,132,255],[132,132,148,255],[156,156,165,255],[173,173,189,255],[198,198,206,255],[214,214,222,255],[239,239,239,255],[255,255,255,255]],np.uint8)
def mask_text(text, font, size, w,h):
    # Rasterize straight into the native cell. No scaling of the finished image.
    while True:
        f=ImageFont.truetype(ROOT+font+'.otf',size)
        b=f.getbbox(text)
        if b[2]-b[0]<=w-2 and b[3]-b[1]<=h-2:break
        size-=1
        assert size>=6,text
    im=Image.new('L',(w,h));ImageDraw.Draw(im).text(((w-(b[2]-b[0]))//2-b[0],(h-(b[3]-b[1]))//2-b[1]),text,font=f,fill=255)
    return np.asarray(im),size
def native_number(e,reference=None):
    # Swizzled 4-bit embedded atlas, not number.txp.
    oldraw=e[NUM:NUM+N];q=unsw(oldraw,256,256,4);old=q.copy()
    assert H(oldraw)=='00b8f312c6f1e0f68b69beef130f4ccc52a16f963fa0e80fa6944df82365409a'
    if reference is not None:assert np.array_equal(CLUT[q],np.asarray(Image.open(reference).convert('RGBA')))
    boxes=[]
    def glyph(y,x,z):return old[y:y+16,x:z].copy()
    # Individual glyph crops use native outlines and pixel height.
    g={c:glyph(y,x,z) for c,y,x,z in [
       ('L',88,1,16),('V',88,16,31),('H',104,1,17),('P',104,17,31),
       ('S',120,1,17),('A',136,0,14),('T',136,14,26),('D',152,1,14),
       ('E',152,14,26),('F',152,26,38),('I',168,15,24),
       ('N',184,12,25),('R',216,1,14),('M',88,49,67),
       ('O',216,63,78),('U',200,49,64),('G',224,159,172)]}
    # Q: native O plus a descending tail, still 16px tall.
    g['Q']=g['O'].copy();g['Q'][11:14,10:13]=np.maximum(g['Q'][11:14,10:13],np.array([[15,13,0],[3,15,13],[0,3,15]],np.uint8))
    def letters(x,y,w,t):
        # Keep positions of original left-anchored labels; use exactly native glyph
        # height. Adjacent transparent columns can overlap 1 px.
        arr=q[y:y+16,x:x+w];arr[:]=0;off=1
        for c in t:
            a=g[c];assert off+a.shape[1]<=w,(t,off,a.shape,w)
            arr[:,off:off+a.shape[1]]=np.maximum(arr[:,off:off+a.shape[1]],a)
            off+=a.shape[1]-1
        boxes.append(dict(rect=[x,y,w,16],text=t,native_glyphs=True))
    for y,w,t in [(88,40,'NV'),(104,40,'PV'),(120,40,'PH'),(136,43,'ATQ'),(168,43,'PRE'),(200,43,'VEL')]:letters(0,y,w,t)
    letters(48,104,36,'SL')
    def raster(x,y,w,h,t,size,font='NimbusSans-Bold'):
        a,fs=mask_text(t,font,size,w,h)
        r=q[y:y+h,x:x+w];r[:]=0
        edge=binary_dilation(a>20)&~(a>20)
        r[edge]=2
        r[a>20]=np.clip(np.round(3+a[a>20].astype(float)*12/255),3,15).astype(np.uint8)
        boxes.append(dict(rect=[x,y,w,h],text=t,raster_size=fs))
    raster(32,24,104,28,'Fallo',27,'NimbusRoman-Bold')
    # Numeric magnitude labels translated without changing the numeric algorithm.
    raster(0,24,28,28,'×10k',11)
    raster(84,88,30,32,'×100M',10)
    raster(48,136,50,16,'SIG.',15)
    raster(104,120,152,24,'Cargando...',23,'NimbusRoman-BoldItalic')
    raster(48,184,62,16,'Nivel',15)
    raster(48,200,64,16,'¡SUBE!',14)
    raster(48,216,68,16,'¡BAJA!',14)
    for y,t in [(208,'GUARDIA DEF'),(224,'GUARDIA VEL'),(240,'GUARDIA RES')]:raster(120,y,104,16,t,14,'NimbusSansNarrow-Bold')
    allowed=np.zeros_like(q,bool)
    for b in boxes:
        x,y,w,h=b['rect'];allowed[y:y+h,x:x+w]=True
    assert np.array_equal(old[~allowed],q[~allowed])
    raw=sw(q,4);assert len(raw)==N and np.array_equal(unsw(raw,256,256,4),q)
    Image.fromarray(CLUT[q]).save(P/'inspect/embedded_after.png')
    return raw,dict(resource='EBOOT.BIN embedded atlas 089759e0',palette_unchanged=True,pixels_changed=int((q!=old).sum()),boxes=boxes,before=H(oldraw),after=H(raw))
def nearest(rgb,pal):
    # Map only changed pixels to existing indexed colors.
    a=rgb.astype(np.int32).reshape(-1,3);p=pal[:,:3].astype(np.int32)
    return ((a[:,None]-p[None])**2).sum(2).argmin(1).astype(np.uint8).reshape(rgb.shape[:2])
def title(jp,usa):
    assert jp[:16].hex()=='e0011001000100000001010000000100' and usa[:16].hex()=='e0011001000100000001010001000100'
    assert len(jp)==len(usa)==131600
    orig,q,pal=decode(usa,True)
    q=q.copy();old=q.copy();rgb=orig[:,:,:3].astype(np.float64)
    # The provided USA texture is the released Latin-letter logo, already
    # embedded in the original title background. Only its subtitle is changed.
    # Remove letter shapes with a bounded local harmonic fill using existing
    # neighbouring colours. No generated art and no filtering of the rest.
    x,y,w,h=282,122,134,21
    a=rgb[y:y+h,x:x+w];r,g,b=a.transpose(2,0,1)
    gold=(r>120)&(g>100)&(r>=g)&(g>b+20)&(r-g<60)
    gold[-2:]=False
    mask=binary_fill_holes(binary_dilation(gold,iterations=2))
    mask[0,:]=False;mask[-1,:]=False;mask[:,0]=False;mask[:,-1]=False
    # Discrete Laplace interpolation inside the old lettering footprint.
    k=np.array([[0,1,0],[1,0,1],[0,1,0]],float)/4
    fill=a.copy()
    for i in range(250):
        s=np.stack([convolve(fill[:,:,j],k,mode='nearest') for j in range(3)],axis=-1);fill[mask]=s[mask]
    tile=q[y:y+h,x:x+w];tile[mask]=nearest(fill,pal)[mask]
    # Native 15px italic typography matches the gold outline motif.
    # Stroke/face generated at the target pixel size, then mapped to USA CLUT.
    f=ImageFont.truetype(ROOT+'NimbusSansNarrow-BoldOblique.otf',15)
    t='Días del héroe oscuro';box=f.getbbox(t,stroke_width=1)
    assert box[2]-box[0]<=w-2 and box[3]-box[1]<=h-2
    pos=((w-(box[2]-box[0]))//2-box[0],(h-(box[3]-box[1]))//2-box[1])
    a1=Image.new('L',(w,h));a2=Image.new('L',(w,h))
    ImageDraw.Draw(a1).text(pos,t,font=f,fill=255,stroke_width=1,stroke_fill=255)
    ImageDraw.Draw(a2).text(pos,t,font=f,fill=255)
    outline=np.asarray(a1).astype(float)/255;face=np.asarray(a2).astype(float)/255
    base=pal[tile][:,:,:3].astype(float);gcolor=pal[239,:3];dark=pal[0,:3]
    out=base*(1-outline[:,:,None])+gcolor*outline[:,:,None];out=out*(1-face[:,:,None])+dark*face[:,:,None]
    drawn=outline>0;tile[drawn]=nearest(out,pal)[drawn]
    assert np.array_equal(old[:y],q[:y]) and np.array_equal(old[y+h:],q[y+h:]) and np.array_equal(old[y:y+h,:x],q[y:y+h,:x]) and np.array_equal(old[y:y+h,x+w:],q[y:y+h,x+w:])
    Image.fromarray(pal[q]).save(P/'inspect/title_after.png')
    # Preserve target header's linear storage flag, source palette and dimensions.
    dst=jp[:16]+usa[16:1040]+q.tobytes();assert len(dst)==len(jp)
    _,q2,p2=decode(dst,False);assert np.array_equal(q,q2) and np.array_equal(pal,p2)
    return dst,dict(resource='wbg11.txp',rect=[x,y,w,h],subtitle=t,source='supplied USA title texture, no new art',local_pixels_changed=int((q!=old).sum()),before=H(jp),after=H(dst),usa_sha256=H(usa),palette='original USA CLUT, no extra colors; JP linear storage flag retained')
def txp(m,fn):
    fs=iso_files(m);o,n=fs['/PSP_GAME/USRDIR/TXPPACK.DAT'];p=m[o:o+n]
    for i,(k,b) in enumerate(nis(p)):
        if k==fn:
            off,size=struct.unpack_from('<II',p,16+44*i+32);assert size==len(b)
            return o+off,b
    raise KeyError(fn)
def main():
    with open(sys.argv[1],'rb') as f,open(sys.argv[2],'rb') as u,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m,mmap.mmap(u.fileno(),0,access=mmap.ACCESS_READ) as usa:
        assert H(m)==BASE
        (P/'inspect').mkdir(exist_ok=True)
        fs=iso_files(m);o,n=fs['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=m[o:o+n]
        raw,nrep=native_number(e,sys.argv[3] if len(sys.argv)>3 else None)
        to,t=txp(m,'wbg11.txp');_,us=txp(usa,'wbg11.txp');titledata,trep=title(t,us)
        patches=[]
        for off,b in [(o+NUM,raw),(to,titledata)]:
            name=f'patch_{off}.bin';(P/name).write_bytes(b);patches.append([off,name])
        (P/'patches.json').write_text(json.dumps(patches));(P/'edits.json').write_text(json.dumps({'graphics':[nrep,trep]},indent=2,ensure_ascii=False))
if __name__=='__main__':main()
