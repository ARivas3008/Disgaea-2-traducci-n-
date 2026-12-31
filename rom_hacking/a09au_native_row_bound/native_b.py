import struct
import numpy as np
def dec(s):
 size,packed=struct.unpack_from('<II',s,4);assert packed==len(s)-4
 m=s[12];o=bytearray();i=16
 while i<len(s):
  x=s[i];i+=1
  if x!=m:o.append(x);continue
  dd=s[i];i+=1
  if dd==m:o.append(m);continue
  n=s[i];i+=1
  if dd>m:dd-=1
  assert 0<dd<=len(o) and n>0
  o.extend((o[-dd:]*((n+dd-1)//dd))[:n])
 assert len(o)==size;return bytes(o)
def start(s):
 n=struct.unpack_from('<I',s)[0];h=16+32*n;p=h
 for i in range(n):
  t=16+32*i;end=h+struct.unpack_from('<I',s,t)[0];name=s[t+4:t+32].split(b'\0')[0].decode('ascii');assert p<=end<=len(s);yield name,s[p:end];p=end
 assert p==len(s)
def nis(s):
 n=struct.unpack_from('<I',s,12)[0];assert 16+44*n<=len(s)
 for i in range(n):
  t=16+44*i;name=s[t:t+32].split(b'\0')[0].decode('ascii');off,size=struct.unpack_from('<II',s,t+32);assert off+size<=len(s);yield name,s[off:off+size]
def unsw(raw,w,h,nb):
 b=np.frombuffer(raw,np.uint8).reshape(h//8,w*nb//8//16,8,16).transpose(0,2,1,3).reshape(h,w*nb//8)
 if nb==8:return b.copy()
 a=np.empty((h,w),np.uint8);a[:,::2]=b&15;a[:,1::2]=b>>4;return a
def sw(a,nb):
 h,w=a.shape;b=a if nb==8 else a[:,::2]|(a[:,1::2]<<4)
 return b.reshape(h//8,8,w*nb//8//16,16).transpose(0,2,1,3).tobytes()
def atlas(s,bi,ti):
 pos=16
 for i in range(bi):pos+=struct.unpack_from('<I',s,pos)[0]
 n=struct.unpack_from('<I',s,pos)[0];b=s[pos+4:pos+n];offs=struct.unpack_from('<9I',b,20)
 tex=list(struct.iter_unpack('<IHHBBBB',b[offs[4]-4:offs[5]-4]));pals=list(struct.iter_unpack('<II',b[offs[3]-4:offs[4]-4]))
 t,w,h,nb,*_=tex[ti];sz=w*h*nb//8;o=pos+t
 rect=list(struct.iter_unpack('<8H',b[offs[5]-4:offs[6]-4]))
 return dict(o=o,w=w,h=h,nb=nb,raw=s[o:o+sz],pos=pos,tex=tex[ti],pals=pals,paloffs=[pos+p[0] for p in pals],uv=[(i,r) for i,r in enumerate(rect) if r[0]==ti],hdr=struct.unpack_from('<10H',b))
def blocks(s):
 p=16;i=0
 while p<len(s):
  size=struct.unpack_from('<I',s,p)[0]
  if size==0:break
  assert p+size<=len(s)
  yield i,struct.unpack_from('<H',s,p+4)[0]
  i+=1;p+=size


