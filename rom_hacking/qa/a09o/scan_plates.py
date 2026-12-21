#!/usr/bin/env python3
import struct,mmap,pathlib,sys,json,hashlib,collections
import numpy as np
from PIL import Image,ImageDraw
sys.path[:0]=['../a09e','..']
from native_b import unsw,sw,dec,start,nis
from inspect_iso import tree
P=pathlib.Path
sha=lambda b:hashlib.sha256(b).hexdigest()
def pack_members(b):
 n=struct.unpack_from('<I',b,12)[0]
 for i in range(n):
  p=16+44*i;name=b[p:p+32].split(b'\0')[0].decode();o,z=struct.unpack_from('<II',b,p+32);yield name,o,z
def blocks(b):
 n=struct.unpack_from('<I',b)[0];p=16
 if n>200:return
 for i in range(n):
  if p+60>len(b):return
  z=struct.unpack_from('<I',b,p)[0]
  if z<60 or p+z>len(b):return
  s=b[p+4:p+z];h=struct.unpack_from('<10H',s);off=struct.unpack_from('<9I',s,20)
  if not all(4<=v<=z for v in off) or list(off)!=sorted(off):p+=z;continue
  try:
   tex=list(struct.iter_unpack('<IHHBBBB',s[off[4]-4:off[5]-4]));pals=list(struct.iter_unpack('<II',s[off[3]-4:off[4]-4]));uv=list(struct.iter_unpack('<8H',s[off[5]-4:off[6]-4]))
  except struct.error:p+=z;continue
  yield i,p,z,h,tex,pals,uv
  p+=z
def scan(m,include_compressed=False):
 t=tree(m);o,z=t['/PSP_GAME/USRDIR/ANMPACK.DAT'];pack=m[o:o+z]
 for n,oo,zz in pack_members(pack):
  b=pack[oo:oo+zz];compressed=n.endswith('.lzs')
  if compressed:
   if not include_compressed:continue
   b=dec(b)
  for i,p,sz,h,tex,pals,uv in blocks(b):
   for ti,(a,w,hh,nb,_,_,flag) in enumerate(tex):
    if nb!=8 or w not in (512,640) or hh<64 or (w*hh+a)>sz:continue
    rect=[r for r in uv if r[0]==ti]
    # All variants use 512-wide top UV, plus a 128-wide continuation/alternate.
    if not any(r[4]==0 and r[6]==512 and 54<=r[7]<=60 for r in rect):continue
    if not any(r[6]==128 and 54<=r[7]<=60 for r in rect):continue
    if len(pals)<2:continue
    raw=b[p+a:p+a+w*hh];pi=p+pals[1][0];pal=np.frombuffer(b[pi:pi+1024],np.uint8).reshape(256,4)
    q=unsw(raw,w,hh,8) if flag else np.frombuffer(raw,np.uint8).reshape(hh,w).copy()
    yield dict(member=n,block=i,texture=ti,header=h[0],offset=o+oo+p+a if not compressed else None,member_offset=o+oo,member_size=zz,w=w,h=hh,flag=flag,rect=rect,compressed=compressed,pal=pal,q=q,raw=raw)
def logical(d):
 q=d['q'];# Left piece at x0, y0. Right piece in UV x1,y70.
 r=next((r for r in d['rect'] if r[6]==128 and 54<=r[7]<=60),None)
 return np.concatenate([q[:58,:512],q[r[5]-1:r[5]-1+58,:128]],axis=1)
def main(iso):
 with open(iso,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  ds=list(scan(m,True));print('candidates',len(ds))
  im=Image.new('RGB',(640,len(ds)*79),(65,65,65));dr=ImageDraw.Draw(im)
  for i,d in enumerate(ds):
   print(i,d['member'],d['block'],d['texture'],d['header'],d['w'],d['h'],d['offset'])
   a=Image.fromarray(d['pal'][logical(d)]);im.paste(a,(0,i*79+20),a);dr.text((2,i*79),f"{i} {d['member']} b{d['block']} t{d['texture']} ID {d['header']}",fill='white')
  im.save(P(iso).stem+'_all_plates.png')
if __name__=='__main__':main(sys.argv[1])

