"""Update all 18 A09M supplied DLC entries to A09T with cumulative deltas."""
from fix_titles import *
from dlc_delta import encode_delta
from probe import nis
import zipfile
def run():
 p=H/'dlc_inputs';m=next(p.rglob('*A09M*.zip'));r=next(p.rglob('*A09R*.zip'))
 # Bank and marker range are the exact build from fix_titles.py.
 with (H/'A09T.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as a:
  class D:
   def read(self,o,n):return a[o:o+n]
  t=Virtual.tree(D());o,n=t['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=a[o:o+n]
 assert struct.unpack_from('<I',e,0x18d97c)[0]==0x2d480693
 ids={e[BANK+i*112:BANK+(i+1)*112].split(b'\0')[0]:i for i in range(1665,1683)}
 assert len(ids)==18 and ids[b'Cazador de demonios']==1669
 out=P/'deliverables/Disgaea2_A09T_DLC_ES_ACUMULATIVOS_DESDE_A09M.zip'
 rep={'source':'A09M; incorporates A09R alignment and A09T title bank. Requires A09T ISO.','runtime_certified':False,'entries':[]}
 cache={}
 with zipfile.ZipFile(m) as mz,zipfile.ZipFile(r) as rz,zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as dz:
  manifest=json.loads(rz.read('MANIFIESTO.json'))
  for ent in manifest['entries']:
   name=ent['file'];a=mz.read(name);sha0=sha(a)
   assert sha0==ent['source_sha256']
   if sha0 not in cache:
    v=Virtual(rz.read(ent['patch']),a);b=v.read(0,v.size);assert sha(b)==ent['target_sha256']
    ns=dict(nis(b));old=ns['start_jp.lzs'];raw=dec(old);s=dict(start(raw));c=s['char.dat'];d=bytearray(c);changed=[]
    for i,o,t in records(c,246):
     if len(t)>=19:
      assert t in ids
      d[o:o+23]=f'~@{ids[t]:04d}@~'.encode().ljust(23,b'\0')
      assert d[o-23:o]==c[o-23:o] and d[o+23:o+223]==c[o+23:o+223]
      changed.append((i,ids[t]))
    assert len(changed) in (29,30) and (0,1669) in changed and max(len(t) for _,_,t in records(d,246))<=18
    s['char.dat']=bytes(d);nr=base.start_build(raw,s);assert len(nr)==len(raw)
    print('Compressing',name,'records',len(changed),flush=True)
    packed=base.exact_encode(old,nr)
    dest=bytearray(b);count=struct.unpack_from('<I',b,12)[0]
    for j in range(count):
     k=16+j*44
     if b[k:k+32].split(b'\0')[0]==b'start_jp.lzs':
      o,z=struct.unpack_from('<II',b,k+32);assert z==len(packed)
      dest[o:o+z]=packed;break
    else:raise ValueError('no START')
    dst=bytes(dest);assert len(dst)==len(a) and dict(nis(dst))=={**ns,'start_jp.lzs':packed} and dict(start(dec(packed)))==s
    patch=encode_delta(a,dst);pn=name.replace('.EDAT','.xdelta');dz.writestr(pn,patch)
    cache[sha0]={'patch':pn,'source_sha256':sha0,'target_sha256':sha(dst),'patch_sha256':sha(patch),'bytes':len(a),'changed_titles':len(changed),'adell_marker':1669,'dlc_extra_marker':1682,'all_member_extents_preserved':True}
    print('DLC PASS',name,len(patch),flush=True)
   rep['entries'].append({'file':name,**cache[sha0]})
  assert len(cache)==5 and len(rep['entries'])==18;rep['variants']=5
  dz.writestr('MANIFIESTO.json',json.dumps(rep,indent=2)+'\n')
  dz.writestr('LEEME.txt','Deltas acumulativos de los 18 EDAT A09M, incorporan A09R y A09T. Aplicar el delta por nombre/SHA en MANIFIESTO.json sobre el EDAT A09M, no sobre A09R, ni sobre archivos japoneses originales. Requiere ISO A09T. No contiene EDAT originales. Prueba estática de los 18 destinos; no certificación visual/audio del DLC.\n')
 with zipfile.ZipFile(out) as z:assert z.testzip() is None
 (H/'QA_DLC_TITLES.json').write_text(json.dumps(rep,indent=2)+'\n')
 print('DLC ZIP PASS',out.stat().st_size,sha(out.read_bytes()),flush=True)
if __name__=='__main__':run()
