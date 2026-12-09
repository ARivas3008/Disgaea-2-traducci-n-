#!/usr/bin/env python3
"""Read-only JP/EN prologue extractor. Requires numpy and Pillow."""
import argparse, hashlib, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tools/anm'))
from extraer_atlas import blocks, extract, indices, repack
from auditar_iso import read, record, walk, u32
def sha(b):return hashlib.sha256(b).hexdigest()
EXPECTED={
 'JP':('afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55','dbb667917ce652a043b2e36035014400cd9037b8ad40abbbd6e88b5183614bc2',512),
 'EN':('f1ca5053689ac2b3a9c9cd44812161123cf0e42e4217a03fcb6439c1c0695028','7210c9a81a6e5c2a142f30229b3b02bc62ee14abf5eb71c6c1cf2c2bcf1aa8eb',256)
}
def export(path,lang,out):
    iso_hash,member_hash,height=EXPECTED[lang]
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=iso_hash:raise ValueError(lang+' ISO mismatch')
        pvd=read(f,16*2048,2048)
        if pvd[1:6]!=b'CD001':raise ValueError('ISO9660')
        pack=[(l*2048,s) for p,l,s,flags in walk(f,*record(pvd[156:])[:2]) if p.endswith('/ANMPACK.DAT') and not flags&2]
        if len(pack)!=1:raise ValueError('ANMPACK inventory')
        base,size=pack[0];head=read(f,base,16)
        if head[:8]!=b'NISPACK\0':raise ValueError('NISPACK')
        count=u32(head,12);table=read(f,base+16,count*44)
        matches=[]
        for i in range(count):
            t=table[i*44:(i+1)*44]
            if t[:32].split(b'\0')[0]==b'anm7101.dat':
                offset,n,_=struct.unpack_from('<III',t,32)
                if not 16+count*44<=offset<=size-n:raise ValueError('Extent')
                matches.append((i,base+offset,n))
        if len(matches)!=1:raise ValueError('Prologue inventory')
        i,off,n=matches[0];raw=read(f,off,n)
        if sha(raw)!=member_hash or i!=153:raise ValueError('Member mismatch')
    result=dict(iso_sha256=iso_hash,offset=off,index=i,size=n,sha256=sha(raw),blocks=[])
    for k,p,b in blocks(raw):
        ps,ts=extract(b)
        if len(ts)!=1 or len(ps)!=1 or k not in (0,1):raise ValueError('Unexpected atlas')
        row=dict(block=k,palettes=[dict(size=len(pa),sha256=sha(pa)) for _,pa in ps],planes=[])
        pos,w,h,bits,sw,packed=ts[0]
        if (w,h,bits,sw)!=(512,512,8,1) if k==0 else (w,h,bits,sw)!=(512,height,4,1):raise ValueError('Dimensions')
        idx=indices(packed,w,h,bits,sw)
        if repack(idx,bits,sw)!=packed:raise ValueError('Roundtrip')
        pal=np.frombuffer(ps[0][1][:4*(1<<bits)],np.uint8).reshape(-1,4)
        target=out/(('fondo_' if k==0 else 'prologo_')+lang+'.png')
        Image.fromarray(pal[idx]).save(target)
        row['planes'].append(dict(plane=0,offset_member=p+pos,width=w,height=h,bits=bits,swizzle=sw,sha256=sha(packed),png_sha256=sha(target.read_bytes()),roundtrip=True))
        result['blocks'].append(row)
    if len(result['blocks'])!=2:raise ValueError('Missing blocks')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('jp',type=Path);p.add_argument('en',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    result={lang:export(path,lang,a.out) for lang,path in [('JP',a.jp),('EN',a.en)]}
    if result['JP']['blocks'][0]!=result['EN']['blocks'][0]:raise ValueError('Background mismatch')
    (a.out/'QA.json').write_text(json.dumps(result,indent=2)+'\n')
