#!/usr/bin/env python3
"""Regenerate native DLC visual patch from original JP DLC and visual-04 JSON."""
import argparse,base64,binascii,hashlib,io,json,struct,zlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def sha(b):return hashlib.sha256(b).hexdigest()
GROUPS=[
(0,4,5799354,5512966,"fe96431e2881a3a3166163be46fc3977a78731814e441d775e07d7c2f7ed3aed","e457ac32763ee8b066944911f932ea9941658dfe34a8d2b28e8dfe673ec1022c"),
(5,8,5871400,5584322,"3a43d79e4cc5d2db32f1282eb7c072a39bfd2f8c603b1f8b3a1fa7cd23b26c3d","650443615f4a2e09d2100ed475f0d0f989ba721052b0eeb9875b9fa9d72d14e1"),
(9,12,5909417,5621317,"605abe5f19d02744ef2f17582e2e9009cc490afa513cb0bb9379de643e205fb8","171cf80d1afec85b2b08a200f6034fd1d75427146be6d902d65d50e701ea621e"),
(13,16,5955827,5667265,"c93c1b70f8615afccf51e83ea17d99ba4c9a2952986f75d21aae1b22e181e52f","1f657f902f343d72c1b2be468efdf686403e203eb11e8db8b2e1b0f140396295"),
(17,17,5997404,5708599,"c0fc7185c43fc1d7d307e4afe2f1b518ae95a2f4b5e21cd458b5950c6ec232b0","d717b1f76d6d820147e93648c4d2db8033badc5d3b6564fa986a8c6376303ee7")]
def enc(x):return base64.b64encode(zlib.compress(x,9)).decode()
def xor(a,b):
    if len(a)!=len(b):raise ValueError("Length mismatch")
    return bytes(x^y for x,y in zip(a,b))
def make(source,base,font):
    if base is None:
        packed=base64.b64decode(Path(__file__).with_name("dlc_visual_delta.b64").read_text().strip(),validate=True)
        if sha(packed)!="c46ccd63039484e194db420bc733fa597d8e74931d70434a9edb9924ee5bc491":raise ValueError("DLC delta mismatch")
        delta=zlib.decompress(packed)
    else:
        j=json.loads(base.read_text())
        r=next(x for x in j["records"] if x["name"].upper()=="START_JP.LZS")
        delta=zlib.decompress(base64.b64decode(r["xor_zlib_base64"]))[4724393:4727380]
    if len(delta)!=2987 or sum(x!=0 for x in delta)!=2215:raise ValueError("Base patch mismatch")
    records=[]
    for first,last,size,off,orig,target in GROUPS:
        names=[f"DL_JP_{i:02}.EDAT" for i in range(first,last+1)]
        for name in names:
            b=(source/name).read_bytes()
            if len(b)!=size or sha(b)!=orig:raise ValueError(name+" source mismatch")
            old=b[off:off+len(delta)];new=xor(old,delta)
            if sha(b[:off]+new+b[off+len(delta):])!=target:raise ValueError(name+" target mismatch")
        records.append(dict(files=names,size=size,sha256_original=orig,sha256_modified=target,offset=off,length=len(delta),sha256_original_range=sha(old),sha256_modified_range=sha(new)))
    b=(source/"PARAM.PBP").read_bytes()
    if sha(b)!="84f9786496dd920b45c68d8b09be96bfaa4886a768193ee38e6272319dbf60d6":raise ValueError("PBP mismatch")
    if sha(font.read_bytes())!="a4c5bc453ca281d90ea079e596da7ae0dfeb5777497c29ec254e76d97ff6f890":raise ValueError("Font mismatch")
    im=Image.open(io.BytesIO(b[448:14381])).convert("RGBA").convert("RGB")
    d=ImageDraw.Draw(im);d.rectangle((0,60,143,79),fill=(0,0,0));d.text((72,69),"DATOS ADICIONALES",font=ImageFont.truetype(str(font),12),fill="white",anchor="mm")
    f=io.BytesIO();im.save(f,format="PNG",compress_level=9);png=f.getvalue()
    gap=13933-len(png)
    if gap<12:raise ValueError("PNG exceeds budget")
    chunk=b"paDd"+bytes(gap-12)
    png=png[:-12]+struct.pack(">I",gap-12)+chunk+struct.pack(">I",binascii.crc32(chunk)&0xffffffff)+png[-12:]
    sfo=bytearray(b[40:448]);keys,vals,n=struct.unpack_from("<III",sfo,8)
    for i in range(n):
        off,fmt,size,maxlen,vo=struct.unpack_from("<HHIII",sfo,20+i*16)
        if sfo[keys+off:].split(bytes(1))[0]==b"TITLE":
            txt="Disgaea 2 Portable - Paquete adicional".encode()+bytes(1)
            if len(txt)>maxlen:raise ValueError("SFO overflow")
            sfo[vals+vo:vals+vo+maxlen]=txt.ljust(maxlen,bytes(1));struct.pack_into("<I",sfo,20+i*16+4,len(txt))
    b2=b[:40]+bytes(sfo)+png+b[14381:]
    if sha(b2)!="61a06c67d5dbab591a78269972e60e940a173566fa580b99dbd06a63088efce1":raise ValueError("PBP output mismatch")
    return dict(format="D2-DLC-XOR-1",game="ULJS00183",delta_zlib_base64=enc(delta),records=records,pbp=dict(name="PARAM.PBP",size=len(b),sha256_original=sha(b),sha256_modified=sha(b2),delta_zlib_base64=enc(xor(b,b2))))
def main():
    p=argparse.ArgumentParser();p.add_argument("source",type=Path);p.add_argument("base_patch",type=Path,nargs="?");p.add_argument("output",type=Path)
    p.add_argument("--font",type=Path,default=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"));a=p.parse_args()
    result=make(a.source,a.base_patch,a.font)
    with a.output.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write("\n")
if __name__=="__main__":main()
