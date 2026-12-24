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

def decode(b,sw=False,rev=False,pal=0):
 w,h,k=struct.unpack_from('<HHH',b);nb=4 if k==16 else 8
 n=w*h*nb//8;raw=np.frombuffer(b[-n:],dtype=np.uint8)
 if sw and w*nb//8%16==0 and h%8==0:raw=raw.reshape(h//8,w*nb//8//16,8,16).transpose(0,2,1,3).reshape(-1)
 if nb==4:
  q=np.empty(w*h,np.uint8);q[0::2]=raw&15;q[1::2]=raw>>4
  if rev:q=q.reshape(-1,2)[:,::-1].reshape(-1)
 else:q=raw
 cols=np.frombuffer(b[16+pal*k*4:16+(pal+1)*k*4],np.uint8).reshape(k,4)
 return cols[q].reshape(h,w,4),q.reshape(h,w),cols
def unsw(raw,w,h,nb):
 b=np.frombuffer(raw,np.uint8).reshape(h//8,w*nb//8//16,8,16).transpose(0,2,1,3).reshape(h,w*nb//8)
 if nb==8:return b.copy()
 a=np.empty((h,w),np.uint8);a[:,::2]=b&15;a[:,1::2]=b>>4;return a
def sw(a,nb):
 h,w=a.shape;b=a if nb==8 else a[:,::2]|(a[:,1::2]<<4)
 return b.reshape(h//8,8,w*nb//8//16,16).transpose(0,2,1,3).tobytes()

def lzs_replay(s,target):
 # Replay identical original tokens; when not applicable, encode just that token's span
 # as literals or local matching backrefs. Preserve format / max distance / marker.
 orig=dec(s);assert len(orig)==len(target)
 m=s[12];out=bytearray(s[:16]);i=16;pos=0
 def lit(x):out.append(x);out.extend(bytes([m]) if x==m else b'')
 def fallback(p,n):
  end=p+n
  while p<end:
   best=0;bd=0
   if end-p>=4:
    needle=target[p:p+3];q=target.rfind(needle,max(0,p-254),p)
    while q>=max(0,p-254) and q!=-1:
     d=p-q;nn=3
     while nn<min(end-p,255) and target[p+nn]==target[p+nn-d]:nn+=1
     if nn>best:best=nn;bd=d
     if nn==min(end-p,255):break
     q=target.rfind(needle,max(0,p-254),q)
   if best>=4:
    out.extend((m,bd+(bd>=m),best));p+=best
   else:lit(target[p]);p+=1
 while i<len(s):
  st=i;x=s[i];i+=1
  if x!=m:n=1;ok=target[pos]==x
  else:
   d=s[i];i+=1
   if d==m:n=1;ok=target[pos]==m
   else:
    n=s[i];i+=1;d-=d>m
    ok=target[pos:pos+n]==(target[pos-d:pos]*((n+d-1)//d))[:n]
  if ok:out.extend(s[st:i])
  else:fallback(pos,n)
  pos+=n
 assert pos==len(target)
 struct.pack_into('<I',out,8,len(out)-4)
 assert dec(out)==target
 return bytes(out)

def atlas(s,bi,ti):
 pos=16
 for i in range(bi):pos+=struct.unpack_from('<I',s,pos)[0]
 n=struct.unpack_from('<I',s,pos)[0];b=s[pos+4:pos+n];offs=struct.unpack_from('<9I',b,20)
 tex=list(struct.iter_unpack('<IHHBBBB',b[offs[4]-4:offs[5]-4]));pals=list(struct.iter_unpack('<II',b[offs[3]-4:offs[4]-4]))
 t,w,h,nb,*_=tex[ti];sz=w*h*nb//8;o=pos+t
 rect=list(struct.iter_unpack('<8H',b[offs[5]-4:offs[6]-4]))
 return dict(o=o,w=w,h=h,nb=nb,raw=s[o:o+sz],pos=pos,tex=tex[ti],pals=pals,paloffs=[pos+p[0] for p in pals],uv=[(i,r) for i,r in enumerate(rect) if r[0]==ti],hdr=struct.unpack_from('<10H',b))

from PIL import Image, ImageDraw, ImageFont
FONT="/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf"
SERIF="/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf"
def glyph(t,w,h,hh=None,font=FONT,stroke=0,align='center',maxwidth=None):
 f=ImageFont.truetype(font,120);box=f.getbbox(t,stroke_width=stroke*4);im=Image.new('L',(box[2]-box[0]+8,box[3]-box[1]+8));ImageDraw.Draw(im).text((4-box[0],4-box[1]),t,font=f,fill=255,stroke_width=stroke*4,stroke_fill=255);im=im.crop(im.getbbox())
 H=min(h-2,hh or h-2);W=min(w-2,maxwidth or w-2,round(im.width*H/im.height));im=im.resize((max(1,W),max(1,H)),Image.Resampling.LANCZOS)
 mask=np.zeros((h,w),np.uint8);x=(w-W)//2 if align=='center' else (1 if align=='left' else w-W-1);y=(h-H)//2;mask[y:y+H,x:x+W]=np.asarray(im);return mask

def clear_tile(q,p,box,t,hh,fg=15,outline=None,font=FONT,align='center',maxwidth=None):
 x,y,w,h=box;r=q[y:y+h,x:x+w];r[:]=0;g=glyph(t,w,h,hh,font,align=align,maxwidth=maxwidth);a=g.astype(float)/255
 if outline is not None:
  from scipy.ndimage import maximum_filter
  r[maximum_filter(a,size=3)>.27]=outline
 if np.all(p[1:,0:3]==p[15,0:3]):r[:]=np.round(a*15).astype(np.uint8)
 else:r[a>.37]=fg


