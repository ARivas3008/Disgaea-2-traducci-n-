"""A09T candidate: extend historical P21 A03 title indirection from >=20 to >=19.
No original game assets are published. Requires exact prior delta and JP image locally.
"""
import sys, pathlib, struct, hashlib, mmap, json, collections
H=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'a09q_work'))
import build_delta as base
from probe import Virtual,dec,start
from fit import width
P=H.parent
BASE_PATCH='3b6d3e32ff3a9430fd53c98e521257410cda9c87028f3ef6b99c4ffc6c02ee70'
BASE_ISO='6e9c1ddac7d7d2570a703b51eff6de84fb583d613a32a6e8ad7b2fc0478e7193'
BANK=0x18f000
FIRST=1665
NEWPH=0x1bf000
TABLE=0x1bf100
TABLE_VA=0x08d48800
sha=lambda b:hashlib.sha256(b).hexdigest()

def records(data,stride):
 n,n2=struct.unpack_from('<II',data);assert n==n2 and len(data)==8+n*stride
 for i in range(n):
  p=8+i*stride+23;v=data[p:p+23];t=v.split(b'\0',1)[0]
  assert len(t)<23 and not any(v[len(t):])
  yield i,p,t

def fix(e0,inside,outside):
 counts=collections.Counter(t for data,stride in [(inside,246),(outside,258)] for _,_,t in records(data,stride) if len(t)>=19)
 assert len(counts)==17 and sum(counts.values())==51 and counts[b'Cazador de demonios']==2
 ids={t:FIRST+i for i,t in enumerate(sorted(counts))}
 # All five verified A09R START variants contain one additional long DLC title.
 ids[b'Todos los d\xf0Bas juntos']=FIRST+len(ids)
 e=bytearray(e0);oldph=struct.unpack_from('<I',e,28)[0];n=struct.unpack_from('<H',e,44)[0]
 assert n==5 and oldph==0x38cc00
 ph=e[oldph:oldph+n*32];segments=list(struct.iter_unpack('<8I',ph))
 assert all(not (v<=TABLE_VA<v+m) for _,_,v,_,_,m,*_ in segments)
 assert not any(e[NEWPH:TABLE+512])
 assert all(not any(e[BANK+i*112:BANK+(i+1)*112]) for i in ids.values())
 assert struct.unpack_from('<I',e,0x18d97c)[0]==0x2d480681
 struct.pack_into('<I',e,0x18d97c,0x2d480000|FIRST+len(ids))
 oldwidths=list(struct.iter_unpack('<HH',e[0x38b1ec:0x38b1ec+62*4]))
 assert len(oldwidths)==62 and all(width(e,e[BANK+i*112:BANK+(i+1)*112].split(b'\0')[0])==w for i,w in oldwidths)
 for t,i in ids.items():e[BANK+i*112:BANK+(i+1)*112]=t.ljust(112,b'\0')
 widths=oldwidths+[(i,width(e,t)) for t,i in ids.items()]
 table=b''.join(struct.pack('<HH',i,w) for i,w in widths)
 assert struct.unpack_from('<3I',e,0x38b0e8)==(0x3c0808d4,0x2508656c,0x2409003e)
 struct.pack_into('<3I',e,0x38b0e8,0x3c080000|((TABLE_VA+0x8000)>>16),0x25080000|(TABLE_VA&0xffff),0x24090000|len(widths))
 assert len(table)<=512
 e[TABLE:TABLE+len(table)]=table
 e[NEWPH:NEWPH+len(ph)+32]=ph+struct.pack('<8I',1,TABLE,TABLE_VA,0,len(table),len(table),4,16)
 struct.pack_into('<I',e,28,NEWPH);struct.pack_into('<H',e,44,n+1)
 assert e[oldph:oldph+len(ph)]==ph
 def convert(data,stride):
  buf=bytearray(data);changed=[]
  for i,p,t in records(data,stride):
   if t in ids:
    marker=f'~@{ids[t]:04d}@~'.encode();assert len(marker)==8
    buf[p:p+23]=marker.ljust(23,b'\0')
    assert e[BANK+ids[t]*112:BANK+(ids[t]+1)*112].split(b'\0')[0]==t
    assert buf[p-23:p]==data[p-23:p] and buf[p+23:p+stride-23]==data[p+23:p+stride-23]
    changed.append({'record':i,'id':ids[t]})
  assert max(len(t) for _,_,t in records(buf,stride))<=18
  assert len(buf)==len(data)
  return bytes(buf),changed
 inside,x=convert(inside,246);outside,y=convert(outside,258)
 assert len(x)+len(y)==51 and any(v['record']==0 for v in x) and any(v['record']==0 for v in y)
 assert e[BANK+1656*112:BANK+1657*112]==e0[BANK+1656*112:BANK+1657*112]
 return bytes(e),inside,outside,{'historical_fix':'P21 A03, 8b0a557a10290ae9a8b79a15eb6ae188e6f036e4','old_limit':19,'candidate_direct_limit':18,'ids':[{ 'id':i,'width':width(e,t),'records':counts[t]} for t,i in ids.items()],'adell_id':ids[b'Cazador de demonios'],'dlc_extra_id':ids[b'Todos los d\xf0Bas juntos'],'inside':x,'outside':y,'rozy_id_preserved':1656,'prior_width_records':62,'new_width_records':len(widths),'runtime_certified':False,'dlc_variants_tested':False}

def main():
 source=P/'a09q_work/source.iso';delta=P/'deliverables/Disgaea2_A09S_PARCIAL_ACUMULATIVO_JP_ES.xdelta'
 out=P/'deliverables/Disgaea2_A09T_PARCIAL_ACUMULATIVO_JP_ES.xdelta'
 with delta.open('rb') as f,source.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as d,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as s:
  assert sha(d)==BASE_PATCH and sha(s)==base.JP_SHA
  v=Virtual(d,s);tree=v.tree()
  ep='/PSP_GAME/SYSDIR/EBOOT.BIN';sp='/PSP_GAME/USRDIR/START_JP.LZS';cp='/PSP_GAME/USRDIR/CHAR.DAT'
  read=lambda n:v.read(*tree[n])
  e=read(ep);old=read(sp);raw=dec(old);ms=dict(start(raw))
  ne,nc,no,report=fix(e,ms['char.dat'],read(cp));ms['char.dat']=nc
  nr=base.start_build(raw,ms)
  packed=base.exact_encode(old,nr)
  assert len(packed)==len(old) and dict(start(dec(packed)))==ms
  print('A09T: title tables and compression verified; composing',flush=True)
  base.BASE_SHA=BASE_ISO
  report.update(base.compose_target(v,[(tree[ep][0],ne),(tree[sp][0],packed),(tree[cp][0],no)],out))
  report['changed_files']=[ep,sp,cp]
  (H/'QA_TITLES.json').write_text(json.dumps(report,indent=2)+'\n')
  print('PASS',report['patch_sha256'],report['target_sha256'],flush=True)
  # Reconstruct the private target for runtime. Never publish the ISO.
  target=H/'A09T.iso'
  with out.open('rb') as ff,mmap.mmap(ff.fileno(),0,access=mmap.ACCESS_READ) as dd,target.open('wb') as z:
   vv=Virtual(dd,s)
   for q,k,dp,sr in vv.sp:z.write(dd[dp:dp+k] if dp is not None else s[sr:sr+k])
  with target.open('rb') as z:assert hashlib.file_digest(z,'sha256').hexdigest()==report['target_sha256']
if __name__=='__main__':main()
