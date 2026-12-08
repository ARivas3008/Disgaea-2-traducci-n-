#!/usr/bin/env python3
"""Generate RC11V overlay from RC11U manifest and original ULJS00183; no commercial files published."""
import argparse,base64,hashlib,json,struct,zlib,sys
from pathlib import Path
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tools/anm/lote03'))
from generar_anm03 import render_text
SOURCE='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
NAME_FONT='6de96c09bf752e3774583eea6bc3fb0b60f1733c595f22a926c89219ba8ade43'
LEFT=['????','Adell','Rozy','Rozalin','Hanako','Taro','Mamá','Papá','Axel','Directora','Etna','Laharl','Flonne','Escuadrón Prinny','Tink','Fubuki']
RIGHT=['Yukimaru','Hombre enmascarado','Mujer enmascarada','Rey demonio Zenoso','Rey demonio Zenon','Tiburón']
def sha(b):return hashlib.sha256(b).hexdigest()
def names(f,font,out):
    if sha(font.read_bytes())!=NAME_FONT:raise ValueError('Font mismatch')
    f.seek(520048640);a=f.read(32848)
    if sha(a)!='ff90b02a0ee46615a3711318e09f59164c52c1b81faf1b9c6f0451b192d1344c':raise ValueError('name.txp source')
    w,h,mode,aux,n,*_=struct.unpack('<8H',a[:16])
    assert (w,h,mode,n)==(256,256,16,16)
    pal=np.frombuffer(a[16:80],np.uint8).reshape(16,4)
    packed=np.frombuffer(a[80:],np.uint8).reshape(h,w//2)
    ix=np.empty((h,w),np.uint8);ix[:,::2],ix[:,1::2]=packed&15,packed>>4
    new=ix.copy();mask=np.zeros_like(ix,bool)
    for col,labels in enumerate([LEFT,RIGHT]):
        for i,t in enumerate(labels):
            if col==0 and i==0:continue
            x=col*128;y=i*16;mask[y:y+16,x:x+128]=True
            new[y:y+16,x:x+128]=render_text(t,128,16,pal,str(font),outline=1,cap=120)
    assert np.array_equal(new[~mask],ix[~mask])
    rr=a[:80]+(new[:,::2]|(new[:,1::2]<<4)).tobytes()
    assert sha(rr)=='08ee9d44d424c4bf9f318bf49d54712ea562035431656734ed5d6afe8e1eecf5'
    delta=bytes(x^y for x,y in zip(a,rr))
    assert bytes(x^y for x,y in zip(rr,delta))==a
    Image.fromarray(pal[ix]).save(out/'nombres_JP.png')
    Image.fromarray(pal[new]).save(out/'nombres_ES_provisional.png')
    return dict(name='name.txp',offset=520048640,size=len(a),sha256_original=sha(a),sha256_modified=sha(rr),changed_bytes=sum(x!=0 for x in delta),xor_zlib_base64=base64.b64encode(zlib.compress(delta,9)).decode())
def main():
    p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('chapter_manifest',type=Path);p.add_argument('out',type=Path);p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf'));a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    with a.original.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=SOURCE:raise ValueError('Original mismatch')
        pro=json.loads((Path(__file__).parent/'intro_overlay.json').read_text())['records'][0]
        # Normalize ordering to the exact tested local manifest.
        pro={k:pro[k] for k in ('name','offset','size','sha256_original','sha256_modified','changed_bytes','xor_zlib_base64')}
        nam=names(f,a.font,a.out)
        chapter=json.loads(a.chapter_manifest.read_text())
        records=sorted(chapter['records']+[pro,nam],key=lambda r:r['offset'])
        assert len(records)==20 and all(x['offset']+x['size']<=y['offset'] for x,y in zip(records,records[1:]))
        for r in records:
            f.seek(r['offset']);old=f.read(r['size']);assert sha(old)==r['sha256_original']
            d=zlib.decompress(base64.b64decode(r['xor_zlib_base64']));assert len(d)==len(old)
            assert sha(bytes(x^y for x,y in zip(old,d)))==r['sha256_modified']
    for file,rows,expected in [
      ('graphics_overlay.json',[r for r in records if r is not nam],'96563a46cbf9c6574e5198365b147d32aecbf321ad3d38f30e207139cd94b132'),
      ('graphics_with_names_provisional.json',records,'d6c3bc625e64bcd3c2cdd220c68db4de9e0b32c53dece5e8357fea3aa3cd699b'),
      ('names_provisional.json',[nam],'856ffbca3ec6464ea94b7b27c99e22bf493b19779f6250ca67b6e52e440e3d07')]:
        payload=(json.dumps(dict(format='D2-CHAPTER-1',original_sha256=SOURCE,records=rows),indent=2)+'\n').encode()
        assert sha(payload)==expected, 'Manifest serialization mismatch: '+file
        (a.out/file).write_bytes(payload)
if __name__=='__main__':main()
