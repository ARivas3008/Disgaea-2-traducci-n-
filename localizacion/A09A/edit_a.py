#!/usr/bin/env python3
"""A09A native index editing. Run from repository/workspace root with A08Z ISO and catalog."""
import sys,struct,json,mmap,subprocess,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt, binary_dilation
import native_a as n
P=Path(__file__).resolve().parent
FONT='/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf'
SERIF='/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf'
ITALIC='/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-BoldItalic.otf'
if not Path(ITALIC).exists():ITALIC='/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-BoldOblique.otf'
sha=lambda x:hashlib.sha256(x).hexdigest()
def glyph(t,w,h,hh=None,font=FONT,stroke=0,align='center',maxwidth=None):
 f=ImageFont.truetype(font,120);box=f.getbbox(t,stroke_width=stroke*4);im=Image.new('L',(box[2]-box[0]+8,box[3]-box[1]+8));ImageDraw.Draw(im).text((4-box[0],4-box[1]),t,font=f,fill=255,stroke_width=stroke*4,stroke_fill=255);im=im.crop(im.getbbox())
 H=min(h-2,hh or h-2);W=min(w-2,maxwidth or w-2,round(im.width*H/im.height));im=im.resize((max(1,W),max(1,H)),Image.Resampling.LANCZOS)
 mask=np.zeros((h,w),np.uint8);x=(w-W)//2 if align=='center' else (1 if align=='left' else w-W-1);y=(h-H)//2;mask[y:y+H,x:x+W]=np.asarray(im);return mask
def quant(rgba,pal):
 flat=rgba.reshape(-1,4).astype(np.int32);pp=pal.astype(np.int32);result=[]
 for i in range(0,len(flat),4096):
  d=flat[i:i+4096,None,:]-pp[None,:,:];result.append((d*d*np.array([1,1,1,4])).sum(2).argmin(1))
 return np.concatenate(result).astype(np.uint8).reshape(rgba.shape[:2])
def draw(q,p,box,t,hh,color=(255,255,255,255),outline=None,font=FONT,centre=True):
 x,y,w,h=box;r=q[y:y+h,x:x+w];g=glyph(t,w,h,hh,font);a=g.astype(float)/255;dst=p[r].astype(float);orig=dst.copy()
 if outline:
  from scipy.ndimage import maximum_filter
  ga=maximum_filter(a,size=3);dst=dst*(1-ga[:,:,None])+np.array(outline)*ga[:,:,None]
 dst=dst*(1-a[:,:,None])+np.array(color)*a[:,:,None];mask=np.any(dst!=orig,axis=2);r[mask]=quant(dst.astype(np.uint8),p)[mask]
def clear_tile(q,p,box,t,hh,fg=15,outline=None,font=FONT,align='center',maxwidth=None):
 x,y,w,h=box;r=q[y:y+h,x:x+w];r[:]=0;g=glyph(t,w,h,hh,font,align=align,maxwidth=maxwidth);a=g.astype(float)/255
 if outline is not None:
  from scipy.ndimage import maximum_filter
  r[maximum_filter(a,size=3)>.27]=outline
 if np.all(p[1:,0:3]==p[15,0:3]):r[:]=np.round(a*15).astype(np.uint8)
 else:r[a>.37]=fg
def copy_changed(q,p,src_old,src_new,src_h,dst_h):
 old=src_old[:src_h];new=src_new[:src_h];delta=np.any(old!=new,axis=2)
 # Nearest-neighbor mask prevents alteration of any unedited artwork.
 mask=np.asarray(Image.fromarray(delta.astype(np.uint8)*255).resize((q.shape[1],dst_h),Image.Resampling.NEAREST))>0
 rgba=np.asarray(Image.fromarray(new).resize((q.shape[1],dst_h),Image.Resampling.BICUBIC));idx=quant(rgba,p);q[:dst_h][mask]=idx[mask]
def restore(q,mask):
 # deterministic nearest unobscured native pixel, no synthesized background.
 _,inds=distance_transform_edt(mask,return_indices=True);q[mask]=q[tuple(inds)][mask]
def smooth_restore(q,p,mask,steps=120):
 # Diffuse only masked pixels from the unchanged native surroundings.
 _,inds=distance_transform_edt(mask,return_indices=True);rgba=p[q].astype(float)
 rgba[mask]=rgba[tuple(inds)][mask]
 for _ in range(steps):
  a=np.pad(rgba,((1,1),(1,1),(0,0)),mode='edge');avg=(a[:-2,1:-1]+a[2:,1:-1]+a[1:-1,:-2]+a[1:-1,2:])*.25
  rgba[mask]=avg[mask]
 q[mask]=quant(rgba.astype(np.uint8),p)[mask]
def erase_rect(q,p,box):
 x,y,w,h=box;mask=np.zeros(q.shape,bool);mask[y:y+h,x:x+w]=1;smooth_restore(q,p,mask,80)
def weekly(q,p,name):
 old=q.copy()
 # rebuild only original glyph area, from native scanline gradient; retain frame, arrow and shadow.
 # Sample clean band color by column from 14..39 via most common plausible gradient pixel.
 for x in range(72,512):
  if name=='Atlas470' and x>=430:break
  top=15 if x<177 else 14;bottom=37 if x<177 else 39
  if x<166:
   # tab area: smooth interpolation between left and yellow gradient edges, keep diagonal at x>=146
   if x>=146:continue
   f=(x-72)/104;bg=np.array([240-4*f,140+86*f,45+15*f,255])
  else:
   f=(x-177)/335;bg=np.array([238,235-161*f,59,255]) if name=='Atlas239' else np.array([219,208-134*f,85-11*f,255])
  idx=int(quant(bg.astype(np.uint8).reshape(1,1,4),p)[0,0])
  if x<166:
   q[:top,x]=0
   q[top:bottom,x]=idx
   # leave below native tab, only erase outlying original letters using native alpha/background
   if x<145:q[bottom:46,x]=old[bottom:46,68]
  else:q[(15 if name=='Atlas239' else 12):40 if name=='Atlas239' else 37,x]=idx
 # Some original header lettering crosses diagonal: remove pixels in header rectangle only
 # color-based mask for red/dark edges; restore using neighboring gradient row.
 for x in range(145,180):
  for y in range(0,45):
   c=p[q[y,x]]
   if (c[0]>c[1]*1.5 and c[0]>130 or (c[0]<130 and c[3]>200)) and 7<=y<38:
    q[y,x]=q[23,180] if y>=14 else 0
 draw(q,p,(71,5,101,17),'DESTACADO',12,(255,240,186,255),(185,41,23,255))
 draw(q,p,(71,22,101,17),'SEMANAL',12,(255,240,186,255),(185,41,23,255))
 if name=='Atlas239':
  draw(q,p,(180,14,332,26),'Récord de taquilla: Makai Wars,',17,(198,25,21,255),(85,45,14,255))
  # second UV streamed to the right of the first: preserve gradient and its native coordinates.
  for y in range(72,97):
   for x in range(0,105):q[y,x]=old[y,min(127,x+95)]
  draw(q,p,(0,71,128,26),'episodio 2',17,(198,25,21,255),(85,45,14,255))
 else:draw(q,p,(181,12,330,27),'¡Veldime está de moda!',17,(198,25,21,255),(85,45,14,255))
def edit(name,q,p,other):
 if name=='Atlas88':
  clear_tile(q,p,(0,0,72,88),'CUL',43,align='right',maxwidth=39);clear_tile(q,p,(72,0,64,88),'PABLE',43,align='left',maxwidth=61)
 elif name=='Atlas213':
  for box,t in [((0,0,64,64),'DIFI'),((64,0,64,64),'CUL'),((0,64,64,64),'TAD')]:clear_tile(q,p,box,t,45,15,7)
 elif name=='Atlas235':
  clear_tile(q,p,(0,216,112,24),'Confesión',18,15,4)
 elif name=='Atlas248':
  # slanted hand-painted mark in a single native panel; retain all symbols above.
  r=q[54:84,29:64];orig=r.copy();r[(orig==15)|(orig==6)]=10
  draw(q,p,(27,54,39,32),'PROV.',11,(247,247,247,255),font=ITALIC);r[orig==0]=0
 elif name=='Atlas297':
  clear_tile(q,p,(208,168,48,16),'¡FUEGO!',11,1,font=ITALIC)
  clear_tile(q,p,(168,184,72,16),'FIJADO',11,1,font=ITALIC)
 elif name in ('Atlas239','Atlas470'):weekly(q,p,name)
 elif name=='Atlas518':
  # native groups 9/10 use prefix tiles 11/13, shared right suffix 12.
  for box,t in [((0,88,88,80),'APROB'),((88,88,88,80),'RECHAZ'),((0,0,88,88),'ADO')]:clear_tile(q,p,box,t,35,15,12,align='left' if t=='ADO' else 'right')
  for y,t in [(96,'A FAVOR'),(128,'EN CONTRA'),(160,'A FAVOR'),(192,'EN CONTRA')]:clear_tile(q,p,(192,y,64,32),t,19,15,12)
  # dark-court title text only; same original rectangle and border.
  clear_tile(q,p,(15,177,155,36),'ASAMBLEA OSCURA',22,15,12)
 elif name=='Atlas385':
  # preserve handwritten autograph: indices 11..15 belong to signature. Replace text in place, not title.
  for box,t in [((22,112,68,17),'ESCENA'),((101,112,61,17),'TOMA'),((176,112,65,17),'ROLLO'),((17,171,70,17),'FECHA'),((163,171,77,17),'SONIDO'),((17,193,70,15),'PROD.'),((17,215,81,15),'DIRECTOR'),((17,236,86,15),'CÁMARA')]:
   x,y,w,h=box;r=q[y:y+h,x:x+w];orig=r.copy();mask=(r>=5)&(r<=10);restore(r,mask);draw(q,p,box,t,10,(255,239,156,255),(16,8,16,255));r[orig>=11]=orig[orig>=11]
 elif name in ('bg314.txp','Atlas469'):
  # Manual paper polygon and independent line boxes from the native crop (not scaled from another asset).
  if name.startswith('bg'):
   poly=[(22,38),(43,28),(66,38),(67,68),(53,72),(24,54)];boxes=[((30,36,35,14),'¡Una',11),((33,49,33,14),'cámara!',10)]
  else:
   poly=[(12,32),(24,28),(36,34),(36,49),(28,52),(13,42)];boxes=[((17,33,17,9),'¡Una',7),((20,40,15,9),'cámara!',6)]
  maskimg=Image.new('1',(q.shape[1],q.shape[0]));ImageDraw.Draw(maskimg).polygon(poly,fill=1);inside=np.asarray(maskimg)
  old=q.copy();rgb=p[q];paper=inside&(rgb[:,:,0]>200)&(rgb[:,:,1]>195)&(rgb[:,:,2]>150)
  ink=inside&~paper
  if np.any(paper):
   _,ind=distance_transform_edt(~paper,return_indices=True);q[ink]=q[tuple(ind)][ink]
  for box,t,hh in boxes:draw(q,p,box,t,hh,(70,53,40,255),font=ITALIC)
  q[~inside]=old[~inside]
 elif name=='bg302.txp':
  # Native JP text coordinates differ from Atlas142; do not transfer that atlas blindly.
  labels=[((30,19,94,26),'Símbolo misterioso',12),((186,0,70,24),'Rostro aterrador',12),((196,50,157,25),'Brazo poderoso',12),((32,85,55,24),'Cobarde',12),((222,118,125,26),'Gente que huye',12)]
  for box,t,hh in labels:erase_rect(q,p,box)
  for box,t,hh in labels[:2]+labels[3:4]:draw(q,p,box,t,hh,(244,229,204,255),(46,36,28,255))
  draw(q,p,(196,49,157,14),'Brazo poderoso',12,(244,229,204,255),(46,36,28,255))
  draw(q,p,(222,118,125,14),'Gente que huye',12,(244,229,204,255),(46,36,28,255))
  draw(q,p,(199,61,154,15),'100 millones de CV',10,(244,229,204,255),(46,36,28,255))
  draw(q,p,(224,132,121,15),'despavorida',12,(244,229,204,255),(46,36,28,255))
 elif name=='Atlas475':
  erase_rect(q,p,(22,16,212,21));draw(q,p,(22,13,212,26),'¡Felicidades!',17,(255,226,156,255),(84,30,23,255),SERIF)
 elif name=='bg315.txp':
  # preserve original Q and backdrop. Replace only colored title glyphs by local native clone sampling.
  rgb=p[q];Y,X=np.indices(q.shape);zone=(X>=75)&(X<402)&(Y>=9)&(Y<114)
  red=(rgb[:,:,0].astype(int)>rgb[:,:,2].astype(int)+34)&(rgb[:,:,0]>150)&(rgb[:,:,1]<200)
  blue=(rgb[:,:,2].astype(int)>rgb[:,:,0].astype(int)+25)&(rgb[:,:,2]>105)&(rgb[:,:,1]>85)
  light=(rgb[:,:,0]>182)&(rgb[:,:,1]>177)&(rgb[:,:,2]<202)&(rgb[:,:,1].astype(int)>rgb[:,:,2].astype(int)+10)
  mask=zone & ((red&(Y<54))|(blue&(Y<109))|(light&(Y<108)))
  mask=binary_dilation(mask,iterations=1)&zone
  # Q occupies lower right and begins near y=84: explicitly protect its arc.
  mask &= ~((X>273)&(Y>84))
  smooth_restore(q,p,mask,180)
  draw(q,p,(82,9,310,35),'CONCURSO DEL BOLSILLO LLENO',22,(230,95,75,255),(255,236,180,255))
  draw(q,p,(82,44,310,57),'SUBE Y BAJA',42,(75,165,220,255),(255,236,180,255))
 elif name=='Atlas846':
  for i,ch in enumerate('NIVEL ↑'):
   q[:32,i*16:(i+1)*16]=0
   if ch!=' ':clear_tile(q,p,(i*16,0,16,32),ch,22,15,2,SERIF)
  clear_tile(q,p,(144,56,40,24),'¡MIRA!',16,15,2)
  clear_tile(q,p,(192,56,48,24),'¿AYUDA?',16,15,2)
 else:raise ValueError(name)
def main():
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  n.MEM=dict(n.entries(m,*n.INV['/PSP_GAME/USRDIR/ANMPACK.DAT'][:2]));n.TX=dict(n.entries(m,*n.INV['/PSP_GAME/USRDIR/TXPPACK.DAT'][:2]))
  _,r,_,_=n.get(m,'Atlas142');_,r2,_,_=n.get(m,'bg515.txp')
  other={'142':(np.asarray(Image.open(P/'Atlas142_JP.png').convert('RGBA')),r[-1]),'515':(np.asarray(Image.open(P/'bg515.txp_JP.png').convert('RGBA')),r2[-1])}
  names=['Atlas88','Atlas213','Atlas235','Atlas239','Atlas248','Atlas297','Atlas385','Atlas469','Atlas470','Atlas475','Atlas518','bg302.txp','bg314.txp','bg315.txp']
  patches=[];report=[]
  for name in names:
   isstart=name=='Atlas846'
   if isstart:
    o,l,d=n.INV['/PSP_GAME/USRDIR/START_JP.LZS'];l=struct.unpack_from('<I',m,o+8)[0]+4;startpack=m[o:o+l];startdata=n.dec(startpack);members=list(n.start(startdata));s=dict(members)['anm0000.dat'];a=n.atlas(s,69,0);r=n.ref_for(a,s,name);loc=(o,l,None)
   else:a,r,s,loc=n.get(m,name)
   err,sw,bank,q,p,im=r;q=q.copy();old=q.copy();edit(name,q,p,other);raw=n.encode(q,a['nb'],sw)
   assert np.array_equal(n.plane(raw,a['w'],a['h'],a['nb'],sw),q) and q.shape==old.shape
   Image.fromarray(p[q]).save(P/f'{name}_ES_preview.png')
   o,l,di=loc;rec=dict(asset=name,offset=o+a['o'],changed_pixels=int((old!=q).sum()),plane_before=sha(n.encode(old,a['nb'],sw)),plane_after=sha(raw),native_uv=a['uv'],palette=sha(p.tobytes()),swizzle=sw)
   if name in ('Atlas88','Atlas213','Atlas235','Atlas297','Atlas385','Atlas518') or isstart:
    new=bytearray(s);new[a['o']:a['o']+len(raw)]=raw
    if isstart:
     target=bytearray(startdata);pos=16+32*len(members)
     for k,b in members:
      if k=='anm0000.dat':target[pos:pos+len(b)]=new
      pos+=len(b)
     new=target;packed=startpack
    else:packed=m[o:o+l]
    path=P/'compress_input.bin';path.write_bytes(new)
    out=P/'compress_output.bin'
    target_len=l+12000 if isstart else l
    cp=subprocess.run([str(P/'lzs_encoder'),str(path),str(out),str(packed[12]),str(target_len),'0'],capture_output=True,text=True)
    if cp.returncode:
     rec['status']='no integrado: compresión exacta no disponible';rec['compress']=cp.stderr;report.append(rec);print(name,rec['status'],cp.stderr,flush=True);continue
    data=bytearray(packed[:16]+out.read_bytes());struct.pack_into('<I',data,8,len(data)-4);assert len(data)==target_len and n.dec(data)==new
    if isstart:
     orig_size=n.INV['/PSP_GAME/USRDIR/START_JP.LZS'][1];dir_off=n.INV['/PSP_GAME/USRDIR/START_JP.LZS'][2];assert len(data)<=orig_size and struct.unpack_from('<I',m,dir_off)[0]==l
     b=struct.pack('<I',len(data))+struct.pack('>I',len(data));file=f'patch_{dir_off}.bin';(P/file).write_bytes(b);patches.append((dir_off,file))
    off=o;rec['recompressed']=True;rec['offset']=o;rec['recompressed_bytes']=l
   else:off=o+a['o'];data=raw
   file=f'patch_{off}.bin';(P/file).write_bytes(data);patches.append((off,file))
   if name=='Atlas235':
    dupe=649158656;assert m[dupe:dupe+l]==packed
    assert any(b[0]==dupe and b[1]==l for _,b in n.entries(m,647725056,6988559))
    patches.append((dupe,file));rec['duplicate_SHORTANIMEPACK']=dupe
   rec['status']='integrado';rec['patch_bytes']=len(data);report.append(rec);print(name,rec['changed_pixels'],len(data),flush=True)
  (P/'patches.json').write_text(json.dumps(patches,indent=2));(P/'edits.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
