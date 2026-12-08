#!/usr/bin/env python3
"""Native chapter textures: verify original, create reversible overlay, optional apply."""
import argparse, base64, hashlib, json, mmap, struct, zlib
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SOURCE='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
BASE=519602176
TITLES=['La hija única del rey demonio','Rozalin, la mentirosa','Desciende la deidad demoníaca','El plan secreto de Axel','Una promesa torpe','El coliseo','El torneo de las dudas','¡¡Aparece el rey demonio Zenon!!','Invocación del rey demonio','Dos ninjas','El despertar','La toma del castillo de Zenon','La verdad','Escuadrón Maligno Akuranger','Makai Wars','Espectáculo con cena','¡Héroe oscuro!']
NAMES=[f'bg{i}.txp' for i in list(range(110,231,10))+list(range(810,841,10))]
def sha(b): return hashlib.sha256(b).hexdigest()
def inventory(m):
    assert m[BASE:BASE+8]==b'NISPACK\0'
    count=struct.unpack_from('<I',m,BASE+12)[0]; result={}
    for i in range(count):
        p=BASE+16+i*44; n=m[p:p+32].split(b'\0')[0].decode(); off,size,_=struct.unpack_from('<III',m,p+32);result[n]=(BASE+off,size,i)
    return result
def decode(raw):
    assert struct.unpack_from('<8H',raw)[:5]==(480,170,256,0,256) or struct.unpack_from('<8H',raw)[0:3]==(480,170,256)
    assert len(raw)==82640 and struct.unpack_from('<H',raw,8)[0]==256
    pal=np.frombuffer(raw[16:1040],np.uint8).reshape(256,4); idx=np.frombuffer(raw[1040:],np.uint8).reshape(170,480)
    return pal,idx,pal[idx][:,:,:3].copy()
def render(raw,group,title,head,font):
    pal,idx,rgb=decode(raw)
    # Select native text rectangle only; estimate clean art from other cards.
    # The brightest median candidate removes dark letters; inpaint common letters.
    x0,y0,x1,y1=97,48,383,100
    region=rgb[y0:y1,x0:x1].copy(); stack=np.stack([a[y0:y1,x0:x1] for a in group]); lum=stack.astype(np.float32).mean(3)
    order=np.argsort(lum,axis=0); best=np.take_along_axis(stack,order[-2:,:,:,None],axis=0).mean(0).astype(np.uint8)
    # Detect dark ink and light stroke in both rows. Dilate just enough to remove outlines.
    g=cv2.cvtColor(region,cv2.COLOR_RGB2GRAY); med=cv2.medianBlur(g,9)
    ink=((g.astype(int)<med.astype(int)-35)&(g<135)).astype(np.uint8)
    ink=cv2.dilate(ink,np.ones((5,5),np.uint8)); ink[:2]=0;ink[-2:]=0
    candidate=region.copy();candidate[ink!=0]=best[ink!=0]
    # Common text pixels have no clean counterpart: inpaint them locally.
    gray=cv2.cvtColor(candidate,cv2.COLOR_RGB2GRAY); blurred=cv2.medianBlur(gray,9)
    residual=((gray.astype(int)<blurred.astype(int)-30)&(gray<130)&(ink!=0)).astype(np.uint8)
    residual=cv2.dilate(residual,np.ones((3,3),np.uint8));candidate=cv2.inpaint(candidate,residual,3,cv2.INPAINT_TELEA)
    im=Image.fromarray(candidate); draw=ImageDraw.Draw(im)
    for text,y,sz,maxw in [(head,13,19,190),(title,37,21,278)]:
        while True:
            ft=ImageFont.truetype(str(font),sz); b=draw.textbbox((0,0),text,font=ft,stroke_width=1)
            if b[2]-b[0]<=maxw:break
            sz-=1
        draw.text((143,y),text,font=ft,anchor='mm',fill=(37,18,29),stroke_width=1,stroke_fill=(255,232,202))
    pix=np.asarray(im); mask=np.any(pix!=region,axis=2); target=idx.copy(); sub=target[y0:y1,x0:x1]; colors=pix[mask].astype(np.int32); pp=pal[:,:3].astype(np.int32)
    d=((colors[:,None,:]-pp[None,:,:])**2).sum(2); d[:,pal[:,3]!=255]+=1000000;sub[mask]=d.argmin(1)
    changed=target!=idx; assert not changed[:y0].any() and not changed[y1:].any() and not changed[:,:x0].any() and not changed[:,x1:].any()
    out=raw[:1040]+target.tobytes(); assert len(out)==len(raw)
    return out,Image.fromarray(pal[target][:,:,:3]),int(changed.sum())
def generate(iso,out,font,closing):
    out.mkdir(parents=True,exist_ok=True)
    with iso.open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
        if sha(m)!=SOURCE:raise ValueError('Original incorrecto')
        inv=inventory(m); raws={n:m[inv[n][0]:inv[n][0]+inv[n][1]] for n in NAMES}; imgs=[decode(raws[n])[2] for n in NAMES]; records=[]
        for i,(n,title) in enumerate(zip(NAMES,TITLES)):
            head=f'Capítulo {i+1}' if i<12 else 'Capítulo final' if i==12 else f'Capítulo {i-12}'
            a=raws[n]; b,im,c=render(a,imgs[:13] if i<13 else imgs[13:],title,head,font)
            delta=bytes(x^y for x,y in zip(a,b));assert bytes(x^y for x,y in zip(b,delta))==a
            im.save(out/(n+'.png'));off,size,index=inv[n];records.append(dict(name=n,offset=off,size=size,index=index,sha256_original=sha(a),sha256_modified=sha(b),changed_bytes=c,xor_zlib_base64=base64.b64encode(zlib.compress(delta,9)).decode()))
        old=json.loads(closing.read_text())
        r=next(r.copy() for r in old['records'] if r['name']=='anm8448.dat/block5/plane0')
        a=m[r['offset']:r['offset']+r['size']]; delta=zlib.decompress(base64.b64decode(r['xor_zlib_base64']))
        assert sha(a)==r['sha256_original'] and len(delta)==len(a)
        assert sha(bytes(x^y for x,y in zip(a,delta)))==r['sha256_modified']
        r['changed_bytes']=sum(x!=0 for x in delta);records.append(r)
        records.sort(key=lambda r:r['offset']);(out/'chapter_overlay.json').write_text(json.dumps(dict(format='D2-CHAPTER-1',original_sha256=SOURCE,records=records),indent=2)+'\n')
    return records
def apply(iso,manifest):
    j=json.loads(manifest.read_text());assert j['format']=='D2-CHAPTER-1'; pending=[]
    with iso.open('r+b') as f:
        for r in j['records']:
            f.seek(r['offset']);a=f.read(r['size']);h=sha(a)
            if h==r['sha256_modified']:continue
            if h!=r['sha256_original']:raise ValueError('Conflict '+r['name'])
            delta=zlib.decompress(base64.b64decode(r['xor_zlib_base64']));assert len(delta)==len(a); b=bytes(x^y for x,y in zip(a,delta));assert sha(b)==r['sha256_modified'];pending.append((r,b))
        for r,b in pending:f.seek(r['offset']);f.write(b)
        f.flush()
        for r in j['records']:f.seek(r['offset']);assert sha(f.read(r['size']))==r['sha256_modified']
    print('Verified',len(j['records']),'native chapter resources')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('iso',type=Path);p.add_argument('out',type=Path);p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'));p.add_argument('--closing',type=Path,default=Path(__file__).resolve().parents[2]/'tools/anm/lote03/parche_ANM03_aislado.json');p.add_argument('--apply',action='store_true');a=p.parse_args()
    if a.apply:apply(a.iso,a.out)
    else: print(len(generate(a.iso,a.out,a.font,a.closing)))
