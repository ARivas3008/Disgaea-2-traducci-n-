import pathlib,sys,json,hashlib,struct,mmap,glob
from build_u import build,sha,width,OFF,SIZE,START
from build_u import spans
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

root=pathlib.Path(__file__).parent
base=pathlib.Path(sys.argv[1]).read_bytes();actual=pathlib.Path(sys.argv[2]).read_bytes()
out,e,r=build(base);assert out==actual
original=pathlib.Path(sys.argv[3])
with original.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
ss=list(spans(out));assert ss==list(spans(base))
def extract(d,off,n):
 parts=[]
 for p,k,dp,src in ss:
  lo=max(p,off);hi=min(p+k,off+n)
  if lo<hi:
   assert dp is not None;parts.append(d[dp+lo-p:dp+hi-p])
 x=b''.join(parts);assert len(x)==n;return x
oldstart=extract(base,START,4877879);newstart=extract(actual,START,4877879)
oldmembers=dict(start(dec(oldstart)));newmembers=dict(start(dec(newstart)))
assert oldmembers.keys()==newmembers.keys()
changed=[k for k in oldmembers if oldmembers[k]!=newmembers[k]]
assert changed==['InProgramTxtDB.dat']
before=oldmembers[changed[0]];after=newmembers[changed[0]]
assert after==before[:0xc84]+b'Salir   '+before[0xc8c:]
a=before[8:].split(b'\0\0');b=after[8:].split(b'\0\0')
assert len(a)==len(b) and a[118]==b'Rendirse' and b[118]==b'Salir   ' and a[:118]==b[:118] and a[119:]==b[119:]
# Authenticate source and full output with VCDIFF replay.
dig=hashlib.sha256();n=0
with original.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
 for p,k,dp,src in ss:
  assert p==n
  dig.update(out[dp:dp+k] if dp is not None else m[src:src+k]);n+=k
assert n==862797824
print('ISO',n,dig.hexdigest(),'EBOOT',sha(e),'patch',sha(out),'DB IDs preserved',len(a),'members unchanged',len(oldmembers)-1)
print('marker widths',len(r['map_widths']),min(r['map_widths']),max(r['map_widths']))
# Geometry widths (native measured glyph width including kerning).
legend=[(27,b'\x81\x9bAceptar'),(96,a[546]),(169,b'SELECT'),(194,a[547]),(255,a[545]),(317,b'\x81\xa0'),(331,b'Kanji')]
# SELECT/square are real sprite footprints, not text.
spans_px=[(x,x+(25 if x==169 else 14 if x==317 else width(e,s))) for x,s in legend]
assert all(z<=y for (x,z),(y,_) in zip(spans_px,spans_px[1:])) and spans_px[-1][1]<=19+375-8
print('keyboard legend',spans_px)
assert all(27+width(e,a[i])<=19+154-8 for i in range(456,463))
assert 19+154<183 and 183+229==412 and 19+233<266 and 266+195==461
# All map marker IDs in both known tables covered.
# external DUNGEON is in original extent, but target can contain patched literals.
def read_target(off,n):
 out=bytearray()
 with original.open('rb') as f:
  for p,k,dp,src in ss:
   lo=max(p,off);hi=min(p+k,off+n)
   if lo<hi:
    if dp is not None:out.extend(actual[dp+lo-p:dp+hi-p])
    else:f.seek(src+lo-p);out.extend(f.read(hi-lo))
 assert len(out)==n;return bytes(out)
for data in [oldmembers['dungeon.dat'],read_target(579338240,13208)]:
 count=struct.unpack_from('<I',data)[0];assert len(data)>=8+count*80
 import re
 ids=[];direct=[]
 for i in range(count):
  s=data[8+i*80:8+i*80+22].split(b'\0')[0]
  m=re.fullmatch(rb'~@([0-9]{4})@~',s)
  if m:ids.append(int(m.group(1)))
  else:direct.append(s)
 assert all(199<=i<=282 for i in ids)
 print('map inventory',count,'markers',len(ids),'direct',len(direct),'max direct width',max(map(lambda s:width(e,s),direct)))
