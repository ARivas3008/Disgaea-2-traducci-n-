#!/usr/bin/env python3
"""Regenerate the three native visual-04 TXP edits from a verified ULJS00183 ISO.
Optional --base-patch is the cumulative visual-03 JSON; without it only visual-04 edits are emitted.
Requires Pillow 12.3.0, NumPy 2.3.5, OpenCV 4.13.0, original matching DejaVu fonts.
No ISO writes. Output is a reversible D2-XOR-1 JSON.
"""
import argparse, base64, hashlib, json, struct, zlib
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SOURCE="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
BASE03="938c9ab2049eadc80b314681891a99868f5a452a60a8faa6ec7faaafc7cfe734"
FINAL04="07a1d69f293583c123719fa47a14acaf61e04ad9c8f73a85282aa3ffea11e04f"
RECORDS=[
("bg301.txp",5,519933952,"177b44475ac59f21eb7f47225576097b49f35094fcb0a5130ccd3e780cc645d1","7dd7feff5f75badabc967b689670b26c6c48d68e22144c68579efc076396e685"),
("bg801.txp",60,523327488,"721def4d2e485b9c34bdb6dfcc193ab631b5e81b1607db8a025fc6bcc5f27287","564466fd7f54e63047d15539a9380b4ec97dbbcc7dc46f4ea5ad5ccbc386325e"),
("bg307.txp",195,531625984,"06ce21e76f4141ea9b20f1eb446c739cb6e5cd5363ec89f61c9704cf3e0b18f2","34d04a4c211c6f9287ea3a60e58c1da10bc9c4376e7a0b95b2a90aceba3b352a")]
def sha(x):return hashlib.sha256(x).hexdigest()
def edit(raw,name,serif,sans):
    w,h,mode,aux,n,*_=struct.unpack_from("<8H",raw)
    if (w,h,mode,n)!=(480,170,256,256):raise ValueError("Unexpected TXP")
    pal=np.frombuffer(raw[16:16+4*n],dtype=np.uint8).reshape(-1,4)
    idx=np.frombuffer(raw[16+4*n:],dtype=np.uint8).reshape(h,w)
    rgb=pal[idx][:,:,:3].copy()
    m=np.zeros((h,w),np.uint8)
    wait=name=="bg307.txp"
    rects=[(8,148,478,170)] if wait else [(68,116,93,138),(40,139,172,160)]
    for x0,y0,x1,y1 in rects:m[y0:y1,x0:x1]=255
    im=Image.fromarray(cv2.inpaint(rgb,m,3,cv2.INPAINT_TELEA))
    if wait:
        overlay=Image.new("RGBA",im.size)
        ImageDraw.Draw(overlay).rectangle((8,148,477,169),fill=(16,26,38,125))
        im=Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB")
        ImageDraw.Draw(im).text((240,158),"Por favor, permanezcan a la espera.",font=ImageFont.truetype(str(sans),17),fill=(240,240,230),stroke_width=1,stroke_fill=(30,30,40),anchor="mm")
    else:
        color=tuple(map(int,np.percentile(rgb[139:159,44:166,:].reshape(-1,3),5,axis=0)))
        draw=ImageDraw.Draw(im)
        draw.text((78,126),"YO",font=ImageFont.truetype(str(serif),14),fill=color,anchor="mm")
        draw.text((105,149),"AXEL",font=ImageFont.truetype(str(serif),23),fill=color,anchor="mm")
    pix=np.asarray(im)[m!=0].astype(np.int32)
    pp=pal[:,:3].astype(np.int32)
    dist=((pix[:,None,:]-pp[None,:,:])**2).sum(2)
    dist[:,pal[:,3]!=255]+=1000000
    newidx=idx.copy()
    newidx[m!=0]=dist.argmin(1)
    if not np.array_equal(idx[m==0],newidx[m==0]):raise ValueError("Outside-region mutation")
    return raw[:16+4*n]+newidx.tobytes()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("iso",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--base-patch",type=Path)
    p.add_argument("--serif",type=Path,default=Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
    p.add_argument("--sans",type=Path,default=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    a=p.parse_args()
    if a.output.exists() or a.iso.stat().st_size!=854360064:raise ValueError("Output exists or ISO size invalid")
    if sha(a.serif.read_bytes())!="8cb29f7db250ebb2551a6ce2c1e0bfd5a0eb520e9e233370db0493e82e1f36f7" or sha(a.sans.read_bytes())!="57f73e11f51999432bf7ab22ce55b6f945d5eca1bf824404cfa9ec2e3718c84e":raise ValueError("Font mismatch")
    j=json.loads(a.base_patch.read_text()) if a.base_patch else dict(format="D2-XOR-1",game="ULJS00183",iso_size=854360064,iso_sha256=SOURCE,records=[])
    if j["iso_sha256"]!=SOURCE or (a.base_patch and j["modified_iso_sha256"]!=BASE03):raise ValueError("Base patch mismatch")
    with a.iso.open("rb") as f:
        for name,index,offset,orig,target in RECORDS:
            f.seek(offset);raw=f.read(82640)
            if sha(raw)!=orig:raise ValueError(name+" original mismatch")
            new=edit(raw,name,a.serif,a.sans)
            if sha(new)!=target:raise ValueError(name+" target mismatch; check dependency versions")
            delta=bytes(x^y for x,y in zip(raw,new))
            j["records"].append(dict(name=name,container="TXPPACK.DAT",index=index,offset=offset,size=len(raw),sha256_original=orig,sha256_modified=target,changed_bytes=sum(x!=0 for x in delta),xor_zlib_base64=base64.b64encode(zlib.compress(delta,9)).decode()))
    j["records"].sort(key=lambda r:r["offset"])
    h=hashlib.sha256();h2=hashlib.sha256();last=0
    with a.iso.open("rb") as f:
        for r in j["records"]:
            if r["offset"]<last:raise ValueError("Overlapping ranges")
            left=r["offset"]-last
            while left:
                buf=f.read(min(left,4*1024*1024))
                if not buf:raise ValueError("Truncated ISO")
                h.update(buf);h2.update(buf);left-=len(buf)
            old=f.read(r["size"]);delta=zlib.decompress(base64.b64decode(r["xor_zlib_base64"]))
            if len(old)!=r["size"] or len(delta)!=len(old) or sha(old)!=r["sha256_original"]:raise ValueError("Range mismatch")
            new=bytes(x^y for x,y in zip(old,delta))
            if sha(new)!=r["sha256_modified"] or bytes(x^y for x,y in zip(new,delta))!=old:raise ValueError("Delta mismatch")
            h.update(new);h2.update(old);last=r["offset"]+r["size"]
        for buf in iter(lambda:f.read(4*1024*1024),b""):h.update(buf);h2.update(buf)
    if h2.hexdigest()!=SOURCE or (a.base_patch and h.hexdigest()!=FINAL04):raise ValueError("ISO hash mismatch")
    j["modified_iso_sha256"]=h.hexdigest()
    with a.output.open("x",encoding="utf-8") as f:json.dump(j,f,ensure_ascii=False,indent=2);f.write("\n")
    print(len(j["records"]),h.hexdigest())
if __name__=="__main__":main()
