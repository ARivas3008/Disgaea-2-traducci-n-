import bisect,struct,mmap,glob,hashlib,zipfile,re,sys,collections,string
from vcdiff import spans
from pathlib import Path
class Virtual:
 def __init__(self,delta,source):
  self.d=delta;self.s=source;self.sp=list(spans(delta));self.starts=[p for p,*_ in self.sp];self.size=self.sp[-1][0]+self.sp[-1][1]
 def read(self,a,n):
  assert 0<=a<=a+n<=self.size
  out=bytearray();i=bisect.bisect_right(self.starts,a)-1
  while n:
   p,k,d,s=self.sp[i];q=a-p;z=min(n,k-q);assert z>0
   out.extend(self.d[d+q:d+q+z] if s is None else self.s[s+q:s+q+z]);a+=z;n-=z;i+=1
  return bytes(out)
 def tree(self):
  read=self.read;desc=read(16*2048,2048);assert desc[1:6]==b'CD001';out={}
  def ext(b):return struct.unpack_from('<I',b,2)[0]*2048,struct.unpack_from('<I',b,10)[0]
  def walk(o,n,path):
   b=read(o,n);i=0
   while i<n:
    ln=b[i]
    if not ln:i=(i//2048+1)*2048;continue
    x=b[i:i+ln];i+=ln;a,z=ext(x);k=x[33:33+x[32]]
    if k in (b'\0',b'\1'):continue
    name=path+'/'+k.decode().split(';')[0]
    if x[25]&2:walk(a,z,name)
    else:out[name]=(a,z)
  walk(*ext(desc[156:190]),'');return out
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
def recs(b):
 n,m=struct.unpack_from('<II',b);assert n==m;h=8+n*32
 os=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(n)]+[len(b)-h]
 return [(struct.unpack_from('<I',b,12+i*32)[0],b[h+os[i]:h+os[i+1]]) for i in range(n)]
REF=re.compile(rb'\x01\x7f\x1a([\x20-\x7e]{3})\x00')
def ids(b):return [sum((v-32)*95**(2-j) for j,v in enumerate(m[1])) for m in REF.finditer(b)]
def main():
 with open(glob.glob('upload/*xdelta')[0],'rb') as f,open('a09q_work/source.iso','rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as d,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as s:
  v=Virtual(d,s);t=v.tree();print('file count',len(t),flush=True)
  read=lambda x:v.read(*t[x]);o,n=t['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=read('/PSP_GAME/SYSDIR/EBOOT.BIN')
  b0,b1=struct.unpack_from('<II',e,0x189adc);B=((b0&65535)<<16)|(b1&65535);N=struct.unpack_from('<I',e,0x1897ec)[0]&65535
  print('EBOOT',hex(o),n,'bank',hex(B),N,hex(o+B),flush=True)
  assert all(e[B+i*128:B+i*128+3]==b'\x01\x7f\x1d' for i in range(N))
  rows={i:e[B+i*128:B+(i+1)*128] for i in range(N)}
  candidates={i:[x.decode() for x in [b'COUNTER',b'NEXT',b'UNDERSTAND',b'That\'s right',b'That',b'right!'] if x in r] for i,r in rows.items()}
  candidates={i:x for i,x in candidates.items() if x};print('bank rows',candidates,flush=True)
  st=dict(start(dec(read('/PSP_GAME/USRDIR/START_JP.LZS'))));pk=dict(nis(read('/PSP_GAME/USRDIR/SCRIPTPACK.DAT')))
  out=collections.defaultdict(list)
  for name,blob in {**st,**pk}.items():
   if name.startswith('talk') and name.endswith('.dat'):
    for i,(ev,rb) in enumerate(recs(blob)):
     for ix in ids(rb):
      if ix in candidates:out[ix].append((name,i,ev))
  print('active ISO refs',dict(out),flush=True)
  z=zipfile.ZipFile(glob.glob('upload/*zip')[0]);seen=set()
  for name in z.namelist():
   b=z.read(name);h=hashlib.sha256(b).hexdigest()
   if h in seen:continue
   seen.add(h);l=dict(nis(b));ss=dict(start(dec(l['start_jp.lzs'])));rr=recs(ss['talk00.dat'])
   target=rr[1716];print(name,'record 1716 event:',target[0],'row IDs:',ids(target[1]),'literal target?',b'That' in target[1],flush=True)
   for ix in ids(target[1]):
    print('row',ix,'matches',candidates.get(ix,[]),'sha',hashlib.sha256(rows[ix]).hexdigest(), 'right refs?', b'right' in rows[ix],flush=True)
   rrefs={ix:[] for ix in candidates}
   for ri,(ev,rb) in enumerate(rr):
    for ix in ids(rb):
     if ix in candidates:rrefs[ix].append((ri,ev))
   print('DLC refs', {k:a for k,a in rrefs.items() if a},flush=True)
if __name__=='__main__':main()
