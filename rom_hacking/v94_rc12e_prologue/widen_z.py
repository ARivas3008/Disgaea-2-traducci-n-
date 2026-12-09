#!/usr/bin/env python3
"""RC12E: native 16-pixel correction of the z in vez. No image generation."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
import numpy as np
from PIL import Image
PAL=np.array([[0,0,0,0],[0,0,8,16],[0,0,8,46],[0,0,8,78],[0,0,8,110],[0,0,8,131],[0,0,8,155],[1,1,1,179],[42,42,42,191],[67,67,67,199],[88,88,88,207],[109,109,109,213],[128,128,128,223],[153,153,153,233],[171,171,171,243],[194,194,194,255]],np.uint8)
def sha(b):return hashlib.sha256(b).hexdigest()
def pack(v):
    h,w=v.shape
    p=v[:,::2]|v[:,1::2]<<4
    return p.reshape(h//8,8,w//32,16).transpose(0,2,1,3).tobytes()
def load(path,expected):
    a=np.array(Image.open(path).convert('RGBA'))
    if a.shape!=(512,512,4):raise ValueError('Dimensions')
    ix=np.argmax((a[:,:,None,:]==PAL[None,None,:,:]).all(-1),axis=-1).astype(np.uint8)
    if not np.array_equal(PAL[ix],a) or sha(pack(ix))!=expected:raise ValueError('Palette or source hash')
    return ix
def main(jp,rc12d,out):
    old=pack(load(jp,'4d5f2a5d10fd12b0421be45dafd790498882f602e008f06df3eb00d016c26dad'))
    ix=load(rc12d,'30e02999895c40a73de3807212bf1d3295758d8bc8a5e7feee73cf3a7924e4ca')
    new=ix.copy()
    for y in range(279,284):
        new[y,305:308]=ix[y,304:307]
    new[284,304:307]=[9,7,3]
    ys,xs=np.where(new!=ix)
    assert len(xs)==16 and (xs.min(),ys.min(),xs.max(),ys.max())==(304,279,307,284)
    dest=pack(new)
    assert sha(dest)=='866882f8d748d062b695d1198b55dd8e6256beb2c5edd25cafcacce7478679eb'
    assert sum(x!=y for x,y in zip(pack(ix),dest))==11
    d=bytes(x^y for x,y in zip(old,dest))
    assert bytes(x^y for x,y in zip(dest,d))==old
    rec=dict(name='anm7101.dat/block1/plane0',offset=610682240,size=len(dest),sha256_original=sha(old),sha256_modified=sha(dest),changed_bytes=sum(x!=0 for x in d),xor_zlib_base64=base64.b64encode(zlib.compress(d,9)).decode())
    manifest=dict(format='D2-CHAPTER-1',original_sha256='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55',records=[rec])
    out.mkdir(exist_ok=True,parents=True)
    data=(json.dumps(manifest,indent=2)+'\n').encode()
    (out/'intro_native_overlay.json').write_bytes(data)
    Image.fromarray(PAL[new]).save(out/'prologo_ES_nativo.png')
    print('Manifest:',sha(data))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['jp','rc12d','out']:p.add_argument(name,type=Path)
    a=p.parse_args();main(a.jp,a.rc12d,a.out)
