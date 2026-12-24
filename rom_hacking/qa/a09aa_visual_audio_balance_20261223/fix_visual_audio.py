"""A09AA native indexed HUD and conservative independent audio default levels."""
import struct, hashlib, pathlib, subprocess, tempfile
import numpy as np
from PIL import Image
from native_b import dec,lzs_replay,start
sha=lambda x:hashlib.sha256(x).hexdigest()
ROOT=pathlib.Path(__file__).resolve().parent

def unpack4(raw,sw):
 w,h,m=struct.unpack_from('<HHH',raw); assert m==16
 p=np.frombuffer(raw[-w*h//2:],np.uint8)
 if sw:p=p.reshape(h//8,w//32,8,16).transpose(0,2,1,3).reshape(-1)
 a=np.empty(w*h,np.uint8);a[::2]=p&15;a[1::2]=p>>4
 return a.reshape(h,w).copy()

def pack4(raw,a,sw):
 h,w=a.shape; f=a.reshape(-1);p=f[::2]|(f[1::2]<<4)
 if sw:p=p.reshape(h//8,8,w//32,16).transpose(0,2,1,3).reshape(-1)
 out=raw[:-w*h//2]+p.tobytes()
 assert len(out)==len(raw) and np.array_equal(unpack4(out,sw),a)
 return out

def resize(a,w,h):return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.NEAREST))
def trim(a):
 yy,xx=np.where(a!=0);return a[yy.min():yy.max()+1,xx.min():xx.max()+1]

def chain(raw):
 a=unpack4(raw,True);b=a.copy();assert a.shape==(256,512)
 c=trim(a[216:256,398:512]);de=trim(a[218:256,437:472]);color=trim(a[216:256,260:370])
 top=resize(c,68,17);bot=np.zeros((17,102),np.uint8)
 bot[:,:31]=resize(de,31,17);bot[:,36:]=resize(color,66,17)
 b[218:256,400:512]=0;b[219:236,422:490]=top;b[237:254,405:507]=bot
 assert np.array_equal(a[:218],b[:218]) and np.array_equal(a[:,:400],b[:,:400])
 return pack4(raw,b,True),b

def combo(raw):
 a=unpack4(raw,False);b=a.copy()
 assert a.shape==(128,256) and not a[36:54,119:121].any()
 total=a[36:54,3:119];comb=a[36:54,121:253]
 b[36:54,3:253]=0;b[36:54,3:135]=comb;b[36:54,137:253]=total
 assert np.array_equal(a[:36],b[:36]) and np.array_equal(a[54:],b[54:])
 return pack4(raw,b,False),b

def exact(blob,target):
 r=lzs_replay(blob,target)
 if len(r)>len(blob):
  with tempfile.TemporaryDirectory() as td:
   a,b,c=[pathlib.Path(td)/x for x in ('raw','replay','exact')];a.write_bytes(target);b.write_bytes(r)
   subprocess.run([str(ROOT/'exact_lzs'),str(a),str(b),str(c),str(len(blob))],check=True)
   r=c.read_bytes()
 elif len(r)<len(blob):
  need=len(blob)-len(r);mark=r[12];res=bytearray(r[:16]);i=16;p=0
  while i<len(r):
   l=i;c=r[i];i+=1;n=1
   if c==mark:
    d=r[i];i+=1
    if d!=mark:n=r[i];i+=1
   if need and n>3:
    lit=bytes(x for k in target[p:p+n] for x in ([k,k] if k==mark else [k]));gap=len(lit)-(i-l)
    if 0<gap<=need:res.extend(lit);need-=gap
    else:res.extend(r[l:i])
   else:res.extend(r[l:i])
   p+=n
  assert need==0;struct.pack_into('<I',res,8,len(res)-4);r=bytes(res)
 assert len(r)==len(blob) and dec(r)==target
 return r

def visual(blob):
 src=dec(blob);out=bytearray(src);n=struct.unpack_from('<I',src)[0];head=16+32*n;pos=head;rep={}
 for i in range(n):
  t=16+32*i;end=head+struct.unpack_from('<I',src,t)[0];name=src[t+4:t+32].split(b'\0')[0].decode('ascii')
  if name in ('state2.txp','sys5.txp'):
   old=src[pos:end];new,pix=chain(old) if name=='state2.txp' else combo(old);out[pos:end]=new
   rep[name]={'before':sha(old),'after':sha(new),'same_size':len(old)==len(new),'palette_identical':old[:len(old)-pix.size//2]==new[:len(new)-pix.size//2]}
   if name=='state2.txp':
    Image.fromarray(pix[216:256,398:512]*16).resize((456,160),Image.Resampling.NEAREST).save(ROOT/'chain_preview.png')
   else:Image.fromarray(pix*16).resize((512,256),Image.Resampling.NEAREST).save(ROOT/'combo_preview.png')
  pos=end
 assert set(rep)=={'state2.txp','sys5.txp'}
 result=exact(blob,bytes(out))
 for (a,x),(b,y) in zip(start(src),start(dec(result))):assert a==b and (a in rep or x==y)
 return result,rep

def audio(elf):
 out=bytearray(elf);ph=struct.unpack_from('<I',elf,28)[0];n=struct.unpack_from('<H',elf,44)[0]
 segs=[struct.unpack_from('<8I',elf,ph+32*i) for i in range(n)]
 # Defaults only: BGM 4, scene voice 7, battle voice 7, SFX 6.
 # v0 retains 0x08cd0000 after the first LUI (redundant later LUIs).
 changes={0x08948880:(0x24030006,0x24030004),0x0894888c:(0x3c0208cd,0x24030007),0x0894889c:(0x3c0208cd,0x24030006)}
 for v,(a,b) in changes.items():
  p=next(q+v-va for t,q,va,_,sz,*_ in segs if t==1 and va<=v<va+sz)
  assert struct.unpack_from('<I',elf,p)[0]==a;struct.pack_into('<I',out,p,b)
 return bytes(out),{'before':[6,6,6,6],'after':[4,7,7,6],'addresses':{hex(x):[hex(a),hex(b)] for x,(a,b) in changes.items()},'settings_range_unchanged':[0,9],'saved_settings_not_overwritten':True,'mixer_code_unchanged':True}
