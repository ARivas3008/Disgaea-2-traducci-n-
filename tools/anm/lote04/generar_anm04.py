#!/usr/bin/env python3
"""ANM04 deterministic recipe; original ISO only. No game executable is run."""
import argparse,base64,csv,hashlib,json,zlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SOURCE="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
TARGET="997eda0040263d93f40d5f65161282cc9b60cc3a8c5624a5b6e987548fd56ffd"
FONT_SHA="21f02ebcea75529d3ed9d26e089cd1b9c59a4b784119ba3a96e9bc83cf755ec7"
FONT=Path("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf")
def sha(b):return hashlib.sha256(b).hexdigest()
def hashfile(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def table(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f,delimiter="\t"))
def prem4(p):
 p=np.asarray(p,dtype=np.float32);return np.concatenate([p[...,:3]*p[...,3:4]/255,p[...,3:4]],axis=-1)
def quant4(des,pal):
 pp=prem4(pal);shape=des.shape[:-1]
 x=des.reshape(-1,4);out=np.empty(len(x),np.uint8)
 for pos in range(0,len(x),2048):
  q=x[pos:pos+2048]
  out[pos:pos+len(q)]=((q[:,None]-pp[None])**2).sum(-1).argmin(1)
 return out.reshape(shape)
def text4(ix,pal,rect,label,mode="row",outline=1,font=FONT,fg=None):
 x,y,w,h=rect
 assert x>0 and x+w<ix.shape[1] and y>=0 and y+h<=ix.shape[0]
 src=prem4(pal[ix]);left=src[y:y+h,x-1:x];right=src[y:y+h,x+w:x+w+1]
 t=np.linspace(0,1,w,dtype=np.float32)[None,:,None];bg=left*(1-t)+right*t
 if mode=="plaque":bg=np.broadcast_to(left,(h,w,4)).copy()
 if fg is None:fg=np.array([238,238,238,255])
 edge=np.array([20,20,20,255])
 pp=prem4(pal);f=pp[((pp-prem4(fg))**2).sum(1).argmin()];e=pp[((pp-prem4(edge))**2).sum(1).argmin()]
 fontobj=ImageFont.truetype(str(font),100)
 bb=fontobj.getbbox(label);a=Image.new("L",(bb[2]-bb[0]+8,bb[3]-bb[1]+8));ImageDraw.Draw(a).text((4-bb[0],4-bb[1]),label,fill=255,font=fontobj);a=a.crop(a.getbbox())
 th=h-2*outline-2;tw=min(w-2*outline-2,round(a.width*th/a.height))
 a=a.resize((tw*4,th*4),Image.Resampling.LANCZOS);m=Image.new("L",(w*4,h*4));m.paste(a,((w*4-a.width)//2,(h*4-a.height)//2))
 ed=m.filter(ImageFilter.MaxFilter(8*outline+1)) if outline else m
 fmask=np.asarray(m.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)[...,None]/255
 omask=np.asarray(ed.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)[...,None]/255
 out=bg*(1-omask)+e*omask;out=out*(1-fmask)+f*fmask
 new=quant4(out,pal)
 if mode=="plaque":
  original=ix[y:y+h,x:x+w]
  new=np.where(pal[original,3]<245,original,new)
 ix[y:y+h,x:x+w]=new
def decode(raw,w,h,sw):
 a=np.frombuffer(raw,np.uint8)
 if sw:a=a.reshape(h//8,w//16,8,16).transpose(0,2,1,3)
 return a.reshape(h,w).copy()
def encode(ix,sw):
 h,w=ix.shape
 if sw:ix=ix.reshape(h//8,8,w//16,16).transpose(0,2,1,3)
 return ix.tobytes()
def regenerate(iso,recipe,font):
 if hashfile(iso)!=SOURCE or sha(font.read_bytes())!=FONT_SHA:raise ValueError("source/font mismatch")
 atlases={r["atlas"]:r for r in table(recipe/"DIMENSIONES.tsv")}
 texts=table(recipe/"TEXTOS_EDITADOS.tsv");recs=[];qa=[]
 with iso.open("rb") as f:
  for o in table(recipe/"OCURRENCIAS.tsv"):
   i=o["atlas"];a=atlases[i];w,h,sw=map(lambda k:int(a[k]),("w","h","sw"))
   off=int(o["offset_iso"]);f.seek(off);raw=f.read(w*h)
   f.seek(int(o["offset_clut_iso"]));pb=f.read(1024)
   pal=np.frombuffer(pb,np.uint8).reshape(256,4);ix=decode(raw,w,h,sw);original=ix.copy();mask=np.zeros_like(ix,dtype=bool)
   if encode(ix,sw)!=raw:raise ValueError("roundtrip")
   for r in sorted((r for r in texts if r["atlas"]==i),key=lambda r:int(r["orden"])):
    rect=tuple(int(r[k]) for k in ("x","y","w","h"));x,y,rw,rh=rect
    label=r["es"];mode=r["modo"];outline=int(r["contorno"])
    fg=np.array([90,90,85,255]) if mode in ("row_dark","wrap70_plaque") else np.array([220,15,15,255]) if label=="URGENTE" else None
    if mode=="wrap70_plaque":
     virt=np.concatenate([ix[:58,:512],ix[70:128,:128]],axis=1)
     text4(virt,pal,rect,label,mode="plaque",outline=outline,font=font,fg=fg)
     if w==512:ix[y:y+rh,x:512]=virt[y:y+rh,x:512]
     else:text4(ix,pal,rect,label,mode="plaque",outline=outline,font=font,fg=fg)
     ix[y+70:y+rh+70,:x+rw-512]=virt[y:y+rh,512:x+rw]
     mask[y:y+rh,x:min(x+rw,w)]=True;mask[y+70:y+rh+70,:x+rw-512]=True
    else:
     text4(ix,pal,rect,label,mode="row",outline=outline,font=font,fg=fg);mask[y:y+rh,x:x+rw]=True
   if not np.array_equal(ix[~mask],original[~mask]):raise ValueError("external pixels changed")
   mod=encode(ix,sw);delta=bytes(x^y for x,y in zip(raw,mod))
   qa.append((i,o["miembro"],o["bloque"],o["plano"],sha(raw),sha(mod),sha(pb),int(np.count_nonzero(original!=ix))))
   recs.append(dict(name=f'{o["miembro"]}/block{o["bloque"]}/plane{o["plano"]}',offset=off,size=len(raw),sha256_original=sha(raw),sha256_modified=sha(mod),xor_zlib_base64=base64.b64encode(zlib.compress(delta,9)).decode()))
 recs.sort(key=lambda r:r["offset"]);target=hash_target(iso,recs)
 if target!=TARGET:raise ValueError("ISO output mismatch: "+target)
 return dict(format="D2-XOR-1",iso_size=iso.stat().st_size,iso_sha256=SOURCE,modified_iso_sha256=target,records=recs),qa
def hash_target(iso,recs):
 h=hashlib.sha256();prev=0
 with iso.open("rb") as f:
  for r in recs:
   if r["offset"]<prev:raise ValueError("overlap")
   f.seek(prev);left=r["offset"]-prev
   while left:
    b=f.read(min(left,8*1024*1024));assert b;h.update(b);left-=len(b)
   old=f.read(r["size"]);assert sha(old)==r["sha256_original"]
   new=bytes(x^y for x,y in zip(old,zlib.decompress(base64.b64decode(r["xor_zlib_base64"]))));assert sha(new)==r["sha256_modified"];h.update(new)
   prev=r["offset"]+r["size"]
  for b in iter(lambda:f.read(8*1024*1024),b""):h.update(b)
 return h.hexdigest()
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("iso",type=Path);p.add_argument("output",type=Path);p.add_argument("--recipe",type=Path,default=Path(__file__).parent);p.add_argument("--font",type=Path,default=FONT)
 a=p.parse_args();patch,qa=regenerate(a.iso,a.recipe,a.font);a.output.write_text(json.dumps(patch,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
