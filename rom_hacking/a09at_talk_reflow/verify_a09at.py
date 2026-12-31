"""Independent candidate table readback by record/gap. No emitted game strings."""
import mmap,zipfile,struct,json,collections,hashlib
from pathlib import Path
from native_b import dec,start,nis
from iso9660 import iso_files
from profile import groups,norm,inline,mixed,tw,rid,records,classify,R,COUNT,BANK
from reflow import WIDTH,BYTES
W=Path('.');OUT=W/'out'
def row(m,e):
 b=m[0][1:-1]
 if b[:2]==b'\x7f\x1a':
  i=rid(b[2:]);p=BANK+i*128;q=e[p:p+128]
  assert len(q)==128 and q[:3]==b'\x01\x7f\x1d' and struct.unpack_from('<I',q,124)[0]==0xa09a0000|i
  assert q.index(0,3)<124
  return norm(q[3:q.index(0,3)],'bank'),'bank'
 if b[:2]==b'\x7f\x1d':return norm(b[2:],'mixed'),'mixed'
 return norm(b,'inline'),'inline'
def chain(gg):
 return tuple(x for i,(s,k) in enumerate(gg) for x in ((b' ',) if i else ())+s)
def splitpages(r,g,rr):
 pg=[];out=[]
 for i,(m,x) in enumerate(zip(g,rr)):
  pg.append(x)
  if i==len(g)-1 or r[m.end():g[i+1].start()]==b'\x02':out.append(pg);pg=[]
 return out
def cmp(a,b,e0,e1):
 from profile import getrow
 st=collections.Counter();ra,rb=records(a),records(b);assert len(ra)==len(rb)
 for (ev,x),(ev1,y) in zip(ra,rb):
  assert ev==ev1;st['records']+=1;ga=list(groups(x));gb=list(groups(y));assert len(ga)==len(gb),(ev,len(ga),len(gb))
  p=q=0
  for A,B in zip(ga,gb):
   l,h=A[0].start(),A[-1].end();m,n=B[0].start(),B[-1].end();assert x[p:l]==y[q:m],('control gap',ev);p=h;q=n;st['groups']+=1
   if x[l:h]==y[m:n]:st['unchanged_groups']+=1;continue
   ra0=[row(r,e0) for r in A];rb0=[row(r,e1) for r in B];assert classify(x,A,ra0)=='prose'
   assert chain(ra0)==chain(rb0),(ev,'text changed')
   pg=splitpages(y,B,rb0);assert all(len(t)==3 for t in pg[:-1]) and 1<=len(pg[-1])<=3
   for a1,k in rb0:
    assert tw(a1,k)<=WIDTH and len(inline(a1) if k=='inline' else mixed(a1))+1<=BYTES
    if 2600000<=ev<2700000:assert k=='inline'
   for (a1,k),(b1,k2) in zip(rb0,rb0[1:]):
    first=b1[:b1.index(b' ')] if b' ' in b1 else b1;v=a1+(b' ',)+first
    assert tw(v,k)>WIDTH or len(inline(v) if k=='inline' else mixed(v))+1>BYTES
   st['changed_groups']+=1;st['changed_rows']+=len(B)
  assert x[p:]==y[q:]
 return dict(st)
def data(m):
 fs=iso_files(m);a,b=fs['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=m[a:a+b];a,b=fs['/PSP_GAME/USRDIR/SCRIPTPACK.DAT'];d={k:v for k,v in nis(m[a:a+b]) if k.startswith('talk')};a,b=fs['/PSP_GAME/USRDIR/START_JP.LZS'];d['talk00.dat']=dict(start(dec(m[a:a+b])))['talk00.dat'];return e,d
def main():
 with open('A09AS.iso','rb') as fa,mmap.mmap(fa.fileno(),0,access=mmap.ACCESS_READ) as a,open('A09AT.iso','rb') as fb,mmap.mmap(fb.fileno(),0,access=mmap.ACCESS_READ) as b:
  e0,ta=data(a);e1,tb=data(b);assert e0[BANK:]==e1[BANK:len(e0)]
  z={'iso':{},'dlc':{}}
  for k in ta:
   # Padding at end of START TALK is not a new command; strip only newly added zeros in the last record
   # after verifying all logical data preserves the former padding.
   x=ta[k];y=tb[k]
   # the build appends <=15 zero bytes to align resident TALK; remove known append from QA.
   qa=json.load(open(OUT/'A09AT_QA.json'))
   if k=='talk00.dat':y=y[:qa['tables'][k]['size_after']]
   z['iso'][k]=cmp(x,y,e0,e1);print(k,z['iso'][k],flush=True)
  with zipfile.ZipFile('A09AS_DLC.zip') as a,zipfile.ZipFile(OUT/'Disgaea2_A09AT_DLC_ES_18_EDAT.zip') as b:
   cache={}
   for k in a.namelist():
    x=dict(start(dec(dict(nis(a.read(k)))['start_jp.lzs'])))['talk00.dat'];y=dict(start(dec(dict(nis(b.read(k)))['start_jp.lzs'])))['talk00.dat']
    h=hashlib.sha256(x).hexdigest();y=y[:qa['dlc_talk_variants'][h]['size_after']]
    if h not in cache:cache[h]=cmp(x,y,e0,e1)
    z['dlc'][k]=cache[h]
   print('DLC',len(z['dlc']),len(cache),flush=True)
  (OUT/'A09AT_READBACK_QA.json').write_text(json.dumps(z,indent=2)+'\n')
if __name__=='__main__':main()
