#!/usr/bin/env python3
"""Regenerate isolated ANM03 patch from the original ISO, never modifies ISO."""
import argparse, csv, hashlib, json, base64, zlib, struct, tempfile, subprocess, sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from extraer_atlas import extract, indices, repack, blocks
from auditar_iso import lzs, u32

def sha(b): return hashlib.sha256(b).hexdigest()
def read_tsv(p):
    with p.open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f,delimiter="\t"))
def hashfile(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(8*1024*1024),b""):h.update(b)
    return h.hexdigest()
def render_text(label,w,h,pal,fontpath,outline=2,cap=None):
 scale=4
 font=ImageFont.truetype(fontpath,128)
 bb=font.getbbox(label)
 a=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8));ImageDraw.Draw(a).text((4-bb[0],4-bb[1]),label,font=font,fill=255)
 a=a.crop(a.getbbox())
 th=max(1,h-2*outline-2)
 limit=min(w-2*outline-2,cap or w)
 th=min(th,max(12,round(limit*a.height/a.width)))
 tw=max(1,min(limit,round(a.width*th/a.height)))
 a=a.resize((tw*scale,th*scale),Image.Resampling.LANCZOS)
 m=Image.new('L',(w*scale,h*scale));m.paste(a,((w*scale-a.width)//2,(h*scale-a.height)//2))
 from PIL import ImageFilter
 edge=m.filter(ImageFilter.MaxFilter(2*outline*scale+1)) if outline else m
 fill=np.asarray(m.resize((w,h),Image.Resampling.LANCZOS)).astype(np.float32)/255
 outer=np.asarray(edge.resize((w,h),Image.Resampling.LANCZOS)).astype(np.float32)/255
 # choose original darkest opaque edge, brightest solid interior; interpolation over premultiplied colors
 pal=pal.astype(np.float32)
 bright=pal[np.argmax(pal[:,3]*(1+pal[:,:3].mean(1)))]
 dark=pal[np.argmax(pal[:,3]*(256-pal[:,:3].mean(1)))] if outline else bright
 prem=lambda c: np.r_[c[:3]*c[3]/255,c[3]]
 desired=outer[...,None]*prem(dark)+fill[...,None]*(prem(bright)-prem(dark))
 pp=np.array([prem(c) for c in pal])
 dist=((desired[...,None,:]-pp)**2).sum(-1)
 return np.argmin(dist,axis=-1).astype(np.uint8)

def regenerate(iso, output, recipe, fonts, encoder):
    source="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
    target="a5a067ebabcacd449afac48f61ad7be9cde39b161a7a9f82a87a018fd7e755e7"
    if hashfile(iso)!=source: raise ValueError("ISO incompatible")
    files=["DejaVuSansCondensed-Bold.ttf","DejaVuSansCondensed-BoldOblique.ttf","DejaVuSerifCondensed-Bold.ttf"]
    hashes=["21f02ebcea75529d3ed9d26e089cd1b9c59a4b784119ba3a96e9bc83cf755ec7","ba8db8a1aba41e53aa1401c1a7fe75d66bb027bf6cd66ecaf8d16af70f590358","4793af5cf383f3d4a1b86ca8d030a29de0d2c73b3e0f2d6b0b13e7b5d846a06f"]
    fontbold,fontitalic,fontserif=[str(fonts/f) for f in files]
    for f,h in zip(files,hashes):
        if sha((fonts/f).read_bytes())!=h: raise ValueError("font mismatch")
    rows=defaultdict(list); plans=defaultdict(list)
    for r in read_tsv(recipe/"TEXTOS_EDITADOS.tsv"):rows[int(r["atlas_id"])].append(r)
    for r in read_tsv(recipe/"PLANOS.tsv"):plans[r["member"]].append(r)
    records=[]
    def make_record(o,a,b,name):
        if len(a)!=len(b):raise ValueError("length mismatch")
        delta=bytes(x^y for x,y in zip(a,b))
        if bytes(x^y for x,y in zip(b,delta))!=a:raise ValueError("reverse mismatch")
        records.append(dict(name=name,offset=o,size=len(a),sha256_original=sha(a),sha256_modified=sha(b),xor_zlib_base64=base64.b64encode(zlib.compress(delta,9)).decode()))
    with iso.open("rb") as f:
        for m in read_tsv(recipe/"MIEMBROS_QA.tsv"):
            nm=m["member"]; o=int(m["iso_offset"]); n=int(m["stored_size"])
            f.seek(o);stored=f.read(n);raw=lzs(stored) if nm.endswith(".lzs") else stored
            if sha(raw)!=m["sha_decoded_original"]:raise ValueError(nm+" source")
            dest=bytearray(raw); bmap={k:(p,b) for k,p,b in blocks(raw)}
            for r in plans[nm]:
                i=int(r["atlas_id"]);bk=int(r["block"]);ti=int(r["plane"]);p,b=bmap[bk]
                ps,ts=extract(b);off,w,h,bit,sw,old=ts[ti]
                if p+off!=int(r["offset"]) or len(old)!=int(r["size"]) or sha(old)!=r["sha_original"]:raise ValueError("plane source")
                ix=indices(old,w,h,bit,sw);new=ix.copy();mask=np.zeros_like(ix,dtype=bool)
                pal=np.frombuffer(ps[0][1][:64],np.uint8).reshape(16,4)
                for q in rows[i]:
                    x,y,rw,rh=map(lambda k:int(q[k]),("x","y","w","h"));es=q["es"]
                    if not (0<=x<x+rw<=w and 0<=y<y+rh<=h) or mask[y:y+rh,x:x+rw].any():raise ValueError("rect bounds")
                    mask[y:y+rh,x:x+rw]=True
                    if i==536 and int(q["linea"])==8:
                        a,c=es.split(" / ");new[y:y+rh,:248]=render_text(a,248,rh,pal,fontitalic);new[y:y+rh,248:]=render_text(c,264,rh,pal,fontitalic)
                    elif i in (88,238):
                        new[y:y+rh,x:x+rw]=0;th=24 if i==88 else 44;ty=y+(rh-th)//2
                        new[ty:ty+th,x:x+rw]=render_text(es,rw,th,pal,fontserif,outline=0)
                    else:
                        new[y:y+rh,x:x+rw]=render_text(es,rw,rh,pal,fontitalic if i in (535,536) else fontbold,outline=1 if i==584 else 2,cap=470 if i==388 else 248 if i==584 else None)
                if not np.array_equal(new[~mask],ix[~mask]):raise ValueError("outside pixels")
                rr=repack(new,bit,sw)
                if sha(rr)!=r["sha_modificado"] or not np.array_equal(indices(rr,w,h,bit,sw),new):raise ValueError("plane target")
                dest[p+off:p+off+len(rr)]=rr
                if not nm.endswith(".lzs"):make_record(o+p+off,old,rr,f"{nm}/block{bk}/plane{ti}")
            if sha(dest)!=m["sha_decoded_modificado"]:raise ValueError(nm+" target")
            if nm.endswith(".lzs"):
                with tempfile.TemporaryDirectory() as td:
                    a=Path(td)/"in";b=Path(td)/"out";a.write_bytes(dest)
                    subprocess.run([str(encoder.resolve()),str(a),str(b),str(u32(stored,12)),str(len(stored)),"0"],check=True)
                    new=stored[:16]+b.read_bytes()
                if len(new)!=len(stored) or lzs(new)!=bytes(dest):raise ValueError("LZS target")
                make_record(o,stored,new,nm)
    records.sort(key=lambda r:r["offset"])
    h=hashlib.sha256();prev=0
    with iso.open("rb") as f:
        for r in records:
            if r["offset"]<prev:raise ValueError("overlap")
            f.seek(prev);left=r["offset"]-prev
            while left:
                b=f.read(min(left,8*1024*1024));h.update(b);left-=len(b)
            old=f.read(r["size"])
            h.update(bytes(x^y for x,y in zip(old,zlib.decompress(base64.b64decode(r["xor_zlib_base64"])))))
            prev=r["offset"]+r["size"]
        for b in iter(lambda:f.read(8*1024*1024),b""):h.update(b)
    if h.hexdigest()!=target:raise ValueError("ISO target")
    patch=dict(format="D2-XOR-1",iso_size=iso.stat().st_size,iso_sha256=source,modified_iso_sha256=target,records=records)
    output.write_text(json.dumps(patch,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("iso",type=Path);p.add_argument("output",type=Path);p.add_argument("--recipe",type=Path,default=Path(__file__).parent);p.add_argument("--fonts",type=Path,required=True);p.add_argument("--encoder",type=Path,required=True)
    a=p.parse_args();regenerate(a.iso,a.output,a.recipe,a.fonts,a.encoder)
