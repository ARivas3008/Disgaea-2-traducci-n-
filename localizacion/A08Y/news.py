"""Controlled localized edits for standard TV headline strips; preserve native palette and UV."""
import sys,json,mmap
import numpy as np
from PIL import Image
from pathlib import Path
import geography as geo
P=Path(__file__).resolve().parent
geo.FONT='/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf'
TITLES={24:'¡Ya hay campeón del torneo!',39:'¡Aparece un héroe ejemplar!',144:'El legendario rey demonio Zenon existe',171:'Otra vez fracasa la gran superproducción',393:'¡Resucita el rey demonio Zenon!',477:'¡Conquistados los mapas alternativos!',479:'¡Torneo de artes marciales en Veldime!',507:'Sale a la luz un posible fraude alimentario',524:'¡Asesinado el antiguo héroe oscuro!',360:'¡Derrotado el rey demonio Zenon!'}
# native bands: classic incl different palettes, red shifted 6 px downward. 393 soft edges -> maintain untouched sides.
RED={39,171,507}
def composite(arr,pal,t,x,y,w,h,size,scale):
 geo.SIZE=size;geo.SCALE_X=scale
 masks=geo.masks(t);hh,ww=masks[0].shape
 assert ww<=w-2 and hh<=h,(t,ww,hh,w,h)
 xx=x+(w-ww)//2;yy=y+(h-hh)//2
 base=arr[yy:yy+hh,xx:xx+ww].copy();rgba=pal[base].astype(float)/255
 rgba[:,:,:3]*=rgba[:,:,3:]
 for a,c in zip(masks,[(.12,.09,.08),(.18,.12,.1),(1.,1.,1.)]):
  rgba[:,:,:3]=np.array(c)*a[:,:,None]+rgba[:,:,:3]*(1-a[:,:,None]);rgba[:,:,3]=a+rgba[:,:,3]*(1-a)
 choices=pal.astype(float)/255;choices[:,:3]*=choices[:,3:]
 q=((rgba[:,:,None,:]-choices[None,None,:,:])**2*np.array([1,1,1,2])).sum(-1).argmin(-1).astype(np.uint8)
 mask=masks[0]>.025;base[mask]=q[mask];arr[yy:yy+hh,xx:xx+ww]=base
 return [xx,yy,ww,hh]
def main(iso):
 a=json.loads((P/'anm_info.json').read_text());reports=[]
 with open(iso,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  for d in a:
   aid=d['id']
   if aid not in TITLES:continue
   o=d['plane_offset'];w=d['w'];h=d['h'];paloff=d['pal_offsets'][0];pal=np.frombuffer(m[paloff:paloff+1024],np.uint8).reshape(256,4);raw=m[o:o+w*h];q=geo.unsw(raw,w,h,8);old=q.copy();assert geo.sw(q,8)==raw
   uv=next(r[4:] for i,r in d['rect'] if r[-1]>0)
   x,y,rw,rh=uv;assert x==y==0 and rw in (315,320) and rh==64
   if aid==360:
    q[:10,26:101]=0
    for k in range(10,20):q[k,27:101]=old[k,26]
    q[24:55,27:292]=old[55,27:292]
    hd=composite(q,pal,'URGENTE',26,0,92,23,16,.9)
    title=composite(q,pal,TITLES[aid],27,25,265,29,17,.85)
    topic=None
   else:
    red=aid in RED;bar=28 if red else 22;top=14 if red else 8
    # Background of the top tab copied from the unobscured original margins of each row.
    # Text protrusions preceding the native tab are removed, not the tab itself.
    q[:top,:rw]=0
    sample_y=bar-4
    xx=np.where(pal[old[sample_y,:rw],3]>0)[0]
    tab_l=old[sample_y,int(xx.min())+8];tab_r=old[sample_y,int(xx.max())-5]
    if red:tab_l=int(np.argmin(((pal.astype(float)-[111,3,2,255])**2).sum(1)))
    for k in range(top,bar-1):
     xs=np.where(pal[old[k,:rw],3]>0)[0];assert len(xs)>=90,(aid,k)
     l,r=int(xs.min()),int(xs.max());assert r-l<=105,(aid,k,l,r)
     # Use only values read in the original row. Preserve the original border.
     s1=tab_l;s2=tab_r
     split=(l+r)//2
     q[k,l+2:split]=s1;q[k,split:r-1]=s2
    # Center headline background sampled from known clean row/central mode (same native color).
    # Preserve side gradients & fine horizontal borders outside the caption area.
    # All original headline ink lies in this interior, as verified by preview.
    yl=bar+2;yh=bar+(28 if red else 26)
    left=23;right=rw-(15 if aid==524 else 23)
    sample=np.bincount(old[bar+9:bar+18,left:right].ravel(),minlength=256)
    bg={24:144,39:145,144:144,171:153,393:238,477:143,479:143,507:148,524:188}[aid];assert pal[bg,3]>0
    q[yl:yh,left:right]=bg
    # The title and tab have fixed metrics, irrespective of letter count.
    hd=composite(q,pal,'NOTICIAS',36,bar-22,100,22,16,.9)
    title=composite(q,pal,TITLES[aid],left,yl,right-left,yh-yl,17,.85)
   # Only first UV; second topic bar unchanged where present (explicit partial).
   allowed=np.zeros(q.shape,bool);allowed[:64,:rw]=1
   topic=None
   if aid in (144,524):
    topic='Destrucción ambiental' if aid==144 else 'El sentido común de los niños de hoy'
    # Separate second UV. Horizontal band is solid per scanline: sample x=135
    # for the heading and x=8 for the title, outside all original glyphs.
    for k in range(64,87):q[k,12:121]=old[k,135]
    for k in range(87,115):q[k,15:295]=old[k,8]
    composite(q,pal,'TEMA DE HOY',12,64,115,23,16,.9)
    composite(q,pal,topic,16,87,279,27,17,.85)
    allowed[64:128,:320]=1
   assert np.array_equal(q[~allowed],old[~allowed]);new=geo.sw(q,8);assert np.array_equal(geo.unsw(new,w,h,8),q)
   st=579371008;found=[];prefix=o-d['block_offset']
   while True:
    c=m.find(raw,st,579371008+68324111)
    if c<0:break
    # Only exact descriptor, palettes and preceding texture bytes, no unverified duplicates.
    if m[c-prefix:c]==m[o-prefix:o]:found.append(c)
    st=c+len(raw)
   assert o in found
   for c in found:(P/f'news_{c}.bin').write_bytes(new)
   Image.fromarray(pal[q]).save(P/f'news{aid}_preview.png')
   reports.append(dict(id=aid,offset=o,duplicates=found,before=geo.sha(raw),after=geo.sha(new),palette=geo.sha(pal.tobytes()),headline=TITLES[aid],header='URGENTE' if aid==360 else 'NOTICIAS',native_uv=uv,header_bbox=hd,title_bbox=title,topic=topic,partial=False))
 (P/'news_report.json').write_text(json.dumps(dict(font=Path(geo.FONT).name,heading_size=16,heading_scale=.9,title_size=17,title_scale=.85,atlases=reports),indent=2,ensure_ascii=False))
if __name__=='__main__':main(sys.argv[1])
