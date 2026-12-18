#!/usr/bin/env python3
"""Native incremental A09D corrections over verified A09C. No new game art."""
from pathlib import Path
import struct,json,mmap,sys,subprocess,hashlib
import numpy as np
from PIL import Image
from extra import build_extra
from native_b import dec,start,nis,atlas,decode,unsw,sw,lzs_replay
P=Path(__file__).resolve().parent
EB,EL,BIAS=859052032,3745216,0x8803fac
SO,SD=511639552,52920
VO,VD=518193152,53108
AO,AL=579371008,68324111
BASE='41981dde729c8f6c3c2e54fcde8dd9fef74138b5a7addb61a9e356747f2aedf1'
def sha(b):return hashlib.sha256(b).hexdigest()
def parse(b):
 p=8;r=[]
 for _ in range(1105):
  q=b.index(0,p);assert b[q:q+2]==b'\0\0';r.append(b[p:q]);p=q+2
 assert not any(b[p:]);return r
def pad(s,target):
 z=bytearray(s[:16]);i=16;pos=0;m=s[12];extra=target-len(s);raw=dec(s)
 while i<len(s):
  st=i;x=s[i];i+=1
  if x!=m:n=1
  else:
   d=s[i];i+=1
   if d==m:n=1
   else:
    n=s[i];i+=1
    if n>=4 and extra:
     v=raw[pos];cost=2 if v==m else 1
     if cost<=extra:
      z.extend([v]*cost);z.extend((m,d,n-1));extra-=cost;pos+=n;continue
  z.extend(s[st:i]);pos+=n
 assert extra==0
 struct.pack_into('<I',z,8,len(z)-4);assert len(z)==target and dec(z)==raw
 return bytes(z)
def compress(s,target,key):
 z=lzs_replay(s,target);length=len(s)
 (P/f'{key}_target.bin').write_bytes(target)
 (P/f'{key}_replay.bin').write_bytes(z)
 print(key,'original',length,'replay',len(z),flush=True)
 if len(z)>length:
  subprocess.run([str(P/'exact_lzs'),str(P/f'{key}_target.bin'),str(P/f'{key}_replay.bin'),str(P/f'{key}_exact.bin'),str(length)],check=True)
  z=(P/f'{key}_exact.bin').read_bytes()
 elif len(z)<length:z=pad(z,length)
 assert len(z)==length and dec(z)==target
 return z
def number(b):
 im,q,p=decode(b,True);before=q.copy()
 assert q.shape==(256,256)
 Image.fromarray(im).save(P/'number_before.png')
 # These are native 12-pixel rows. Extract glyphs from the SAME atlas, not system font.
 specs={'L':(36,2,12),'V':(36,15,26),'H':(48,2,13),'P':(48,16,27),'S':(60,2,13),'A':(72,2,13),'T':(72,14,25),'E':(84,15,25),'N':(108,13,23),'R':(132,2,13),'O':(216,11,21)}
 g={k:q[y:y+12,x:X].copy() for k,(y,x,X) in specs.items()}
 # Build Q from native O + small descending diagonal, limited to original 12 rows.
 g['Q']=g['O'].copy();g['Q'][8:11,7:10]=np.maximum(g['Q'][8:11,7:10],np.array([[15,13,0],[13,15,11],[0,13,15]],np.uint8))
 def row(y,w,t):
  r=q[y:y+12,:w];r[:]=0;x=2;gap=1 if len(t)==3 else 3
  for c in t:
   a=g[c];assert x+a.shape[1]<=w,(t,x)
   r[:,x:x+a.shape[1]]=a;x+=a.shape[1]+gap
 for y,w,t in [(36,28,'NV'),(48,28,'PV'),(60,28,'PH'),(72,36,'ATQ'),(96,36,'PRE'),(120,36,'VEL'),(156,32,'SL')]:row(y,w,t)
 # NEW uses a 5-row white font on native dark outline. Retain N, replace E/W
 # with 5x3 V and 5x3 O, contained inside the original 16x7 cell.
 q[101:108,40:56]=3
 pat=['100010111','100010101','100010101','010100101','001000111']
 # N from the existing 4-column sprite, V width 5, O width 3.
 q[102:107,41:45]=before[102:107,41:45]
 for iy,line in enumerate(pat):
  for ix,ch in enumerate(line):
   if ch=='1':q[102+iy,46+ix]=15
 # Final Á: preserve height of whole row, shift just the upper part of A down
 # one pixel, reserve top two rows for its native white acute accent.
 aa=q[229:239,42:53].copy();q[228:240,42:53]=0
 q[230:239,42:53]=np.asarray(Image.fromarray(aa).resize((11,9),Image.Resampling.NEAREST))
 q[228,49]=15;q[229,48]=15
 after=p[q];Image.fromarray(after).save(P/'number_after.png')
 encoded=b[:-q.size//2]+sw(q,4)
 assert len(encoded)==len(b)
 im2,q2,p2=decode(encoded,True);assert np.array_equal(q,q2) and np.array_equal(p,p2)
 return encoded
def main():
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
  assert sha(iso)==BASE
  e=bytearray(iso[EB:EB+EL]);patches=[];insts=[];edited=[];visual=[]
  def patch(o,b):
   name=f'patch_{o}.bin';(P/name).write_bytes(b);patches.append([o,name])
  def word(a,old,new,reason):
   o=a-BIAS;v=struct.unpack_from('<I',e,o)[0];assert v==old,(hex(a),hex(v),hex(old))
   struct.pack_into('<I',e,o,new);insts.append(dict(va=hex(a),before=hex(v),after=hex(new),reason=reason))
  def imm(a,old,new,reason):
   v=struct.unpack_from('<I',e,a-BIAS)[0];assert v>>26==9 and v&65535==old,(hex(a),hex(v),old)
   word(a,v,(v&0xffff0000)|new,reason)
  word(0x8932cc8,0x24490010,0x00404821,'Assembly: use full Aprobación string, not lowercase suffix')
  # Make purchase prompt fit with ○Confirmar ×Cancelar. The 153 px frame expands 12 px left.
  for a,old,new in [(0x891bd2c,308,296),(0x891bd38,153,165),(0x891bd4c,316,304),(0x891bdb0,316,304)]:
   imm(a,old,new,'Purchase dialog: left edge and text anchor; right edge unchanged')
  # Left-anchor narrow warehouse labels 4 px earlier, without moving the independent quantity.
  for a in [0x891bf3c,0x891bf7c,0x894d5dc,0x894d8b0,0x894da64,0x8955908,0x8956f78,0x895893c]:
   imm(a,408,404,'Almacén label: add 4 px right margin')
  imm(0x894d5a4,378,374,'Al almacén: add 4 px right margin')
  patch(EB,bytes(e))
  # Replace records by native byte representation. All other text records and archive members unchanged.
  changes={458:b'Por PV',569:b'Aprobaci\xf0Cn',607:b'Enem. derrot.',888:b'\x81\x9bConfirmar \x81\x7eCancelar',889:b'Comprar y equipar'}
  l=struct.unpack_from('<I',iso,SD)[0];packed=iso[SO:SO+l];raw=dec(packed);members=list(start(raw));buf=bytearray(raw);pos=16+32*len(members)
  for k,b in members:
   if k=='InProgramTxtDB.dat':
    old=parse(b);new=old.copy()
    for i,v in changes.items():new[i]=v;edited.append(dict(id=i,old=old[i].hex(),new=v.hex()))
    bb=(b[:8]+b'\0\0'.join(new)+b'\0\0').ljust(len(b),b'\0');assert len(bb)==len(b) and parse(bb)==new
    buf[pos:pos+len(b)]=bb
   pos+=len(b)
  pack=iso[AO:AO+AL];members2=list(start(bytes(buf)))
  newstart,ext=build_extra(pack,bytes(buf),members2,visual)
  z=compress(packed,newstart,'start');assert [k for (k,a),(j,b) in zip(members,start(dec(z))) if a!=b]==['anm0000.dat','InProgramTxtDB.dat'];patch(SO,z)
  for off,data in ext:patch(AO+off,data)
  pack=iso[AO:AO+AL];an=dict(nis(pack))
  # Copy a previously localized native plane only after full UV, dimensions, and palette equality.
  def sync(dst,bi,source,ti,key):
   a=atlas(source,0,ti);b=atlas(dst,bi,ti)
   assert (a['w'],a['h'],a['nb'],a['uv'])==(b['w'],b['h'],b['nb'],b['uv'])
   n=4*(1<<a['nb']);assert source[a['paloffs'][0]:a['paloffs'][0]+n]==dst[b['paloffs'][0]:b['paloffs'][0]+n]
   off=b['o'];p=np.frombuffer(dst[b['paloffs'][0]:b['paloffs'][0]+n],np.uint8).reshape(-1,4)
   Image.fromarray(p[unsw(b['raw'],b['w'],b['h'],b['nb'])]).save(P/f'{key}_before.png')
   Image.fromarray(p[unsw(a['raw'],a['w'],a['h'],a['nb'])]).save(P/f'{key}_after.png')
   res=dst[:off]+a['raw']+dst[off+len(a['raw']):];assert len(res)==len(dst) and res!=dst
   visual.append(dict(asset=key,before=sha(b['raw']),after=sha(a['raw']),dimensions=[a['w'],a['h']],uv_count=len(a['uv']),palette_unchanged=True))
   return res
  l=struct.unpack_from('<I',iso,VD)[0];packed=iso[VO:VO+l];raw=dec(packed);members=list(start(raw));buf=bytearray(raw);pos=16+32*len(members)
  for k,b in members:
   if k=='anm0002.dat':
    bb=sync(b,30,dec(an['anm9003.lzs']),0,'Assembly_preload_vote')
    bb=sync(bb,31,dec(an['anm9004.lzs']),0,'Assembly_preload_guilty')
    buf[pos:pos+len(b)]=bb
   elif k=='number.txp':
    bb=number(b);buf[pos:pos+len(b)]=bb
    visual.append(dict(asset=k,before=sha(b),after=sha(bb),palette_unchanged=True,rows=['NV','PV','PH','ATQ','PRE','VEL','SL','NVO','MANÁ']))
   pos+=len(b)
  z=compress(packed,bytes(buf),'vm');assert [k for (k,a),(j,b) in zip(members,start(dec(z))) if a!=b]==['anm0002.dat','number.txp'];patch(VO,z)
  for key in ['anm9004','anm9007']:
   name=key+'.dat';b=an[name];bb=sync(b,0,dec(an[key+'.lzs']),0,key+'_uncompressed')
   for i in range(struct.unpack_from('<I',pack,12)[0]):
    p=16+44*i;k=pack[p:p+32].split(b'\0')[0].decode('ascii')
    if k==name:
     off,sz=struct.unpack_from('<II',pack,p+32);assert sz==len(bb);patch(AO+off,bb);break
   else:raise AssertionError(name)
  (P/'patches.json').write_text(json.dumps(patches));(P/'edits.json').write_text(json.dumps(dict(mips=insts,db=edited,visual=visual),indent=2))
if __name__=='__main__':main()
