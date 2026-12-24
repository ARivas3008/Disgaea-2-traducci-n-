from pathlib import Path
from probe import *
from native_b import *
from probe_more import ROW
from fit import width
import json
P=Path(__file__).resolve().parent
ROOT=P.parent
def recs(b):
 n,m=struct.unpack_from('<II',b);assert n==m;h=8+n*32
 os=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(n)]+[len(b)-h]
 return [(struct.unpack_from('<I',b,12+i*32)[0],b[h+os[i]:h+os[i+1]]) for i in range(n)]
def apply(a,d):return b''.join(d[db:db+n] if sb is None else a[sb:sb+n] for _,n,db,sb in spans(d))
sha=lambda b:hashlib.sha256(b).hexdigest()
with open(P/'JP.iso','rb') as f,open(next(ROOT.glob('library-read-*/*A09AA*.xdelta')),'rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
 v=Virtual(d,s);tree=v.tree();read=lambda path:v.read(*tree[path]);e=read('/PSP_GAME/SYSDIR/EBOOT.BIN');B=0x392800;N=struct.unpack_from('<I',e,0x1897ec)[0]&65535
 print('bank',hex(B),N,e[B:B+128].hex(),flush=True);print('first bank', [e[B+i*128:B+(i+1)*128].split(b'\0')[0] for i in [0,1,100,3448]])
 st=dict(start(dec(read('/PSP_GAME/USRDIR/START_JP.LZS'))));pk=dict(nis(read('/PSP_GAME/USRDIR/SCRIPTPACK.DAT')));print('start members',list(st));print('script talk files', [(k,len(b)) for k,b in pk.items() if k.startswith('talk')])
 def inspect(m,title):
  cr=collections.Counter();lens=collections.Counter();example=[];samples=[];bad=[]
  for k,b in m.items():
   if not(k.startswith('talk') and k.endswith('.dat')):continue
   rr=recs(b)
   for i,(ev,rb) in enumerate(rr):
    for match in ROW.finditer(rb):
     raw=match[0][1:-1];marker=raw[:2]==b'\x7f\x1a'
     if marker:
      idx=sum((x-32)*95**(2-j) for j,x in enumerate(raw[2:]));raw=e[B+idx*128+3:B+(idx+1)*128].split(b'\0')[0]
     if not raw:continue
     for x in raw:
      if x<32:cr[x]+=1
     lens[len(raw)]+=1
     if len(samples)<8 and len(raw)>65:samples.append((k,i,ev,raw,rb[:120].hex()))
     if len(raw)>105 and len(example)<10:example.append((k,i,ev,raw))
  print(title,'records',sum(len(recs(b)) for k,b in m.items() if k.startswith('talk') and k.endswith('.dat')),'rows',sum(lens.values()),'control bytes',cr,'length max',max(lens,default=0),flush=True)
  if title=='ISO' or title=='DL_JP_00.EDAT':
   for x in samples:print('sample',x)
   for x in example:print('long',x)
 inspect({**st,**pk},'ISO')
 A=zipfile.ZipFile(next((ROOT/'inputs').glob('*A09M*.zip')));X=zipfile.ZipFile(next(ROOT.glob('library-read-*/*A09X*.zip')));man=json.loads(X.read('MANIFIESTO.json'));seen={}
 for ent in man['entries']:
  a=A.read(ent['file']);assert sha(a)==ent['source_sha256'];dd=X.read(ent['patch']);assert sha(dd)==ent['patch_sha256'];b=apply(a,dd);assert sha(b)==ent['target_sha256']
  if sha(b) in seen:continue
  seen[sha(b)]=ent['file'];m=dict(nis(b));ss=dict(start(dec(m['start_jp.lzs'])));sc=ss['script00.dat'];print('DLC',ent['file'],'other members',list(m),'script commands:',[(c['offset'],sc[c['offset']:c['offset']+c['command_size']]) for c in ent['A09W_narrative_commands']],flush=True)
  inspect(ss,ent['file'])
  (P/(ent['file']+'.talk')).write_bytes(ss['talk00.dat'])
 print('Verified',len(man['entries']),len(seen))
