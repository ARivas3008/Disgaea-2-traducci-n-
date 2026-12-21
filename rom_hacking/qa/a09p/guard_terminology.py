#!/usr/bin/env python3
"""Fail fast on the verified JP–ES entity terminology, graphical variants and DLC.
Run: python guard_terminology.py TARGET.iso MASTER.json DLC.zip approved_atlases.json
This is a scoped consistency gate, not a claim of all-world graphical OCR or runtime QA.
"""
from scan_plates import *
import zipfile,re,collections
from sync_terms import BANK,SLOT,PACKED_WIDTH,DESC,OLD,width
PAT=re.compile(r'(?<![A-Za-z])(?:Usagi|Sammy|Shark)(?![A-Za-z])',re.I)
NAMES={
 ('base/magic.dat','223','0'):'Gran explosión de Conejo',
 ('base/mitem.dat','492','0'):'Diario ilustrado de Conejo',
 ('base/mitem.dat','492','1'):'Otros · Diario de las luchas de Conejo',
 ('00/magic.dat','223','0'):'El conejo y el tiburón',
}
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def records(data):
 n,d=struct.unpack_from('<II',data);assert n==d and 0<n<20000
 base=8+32*n;po=[struct.unpack_from('<I',data,8+32*i)[0] for i in range(n)]+[len(data)-base]
 assert po[0]==0 and sorted(po)==po
 for i,(x,z) in enumerate(zip(po,po[1:])):yield i,data[base+x:base+z]
def main():
 iso,mp,dp,ap=map(P,sys.argv[1:]);raw=mp.read_bytes();master=json.loads(raw)
 assert master['schema']=='disgaea2.game-script-master/1-compact'
 system={(g['resource'],r[0],r[1]):r[4] for g in master['system'] for r in g['entries']}
 narrative='\n'.join(r[7] for section in master['narrative']['sections'] for r in section['entries'])
 assert len(system)==6108 and sum(len(s['entries']) for s in master['narrative']['sections'])==1704
 assert not PAT.search(narrative) and not any(PAT.search(v) for v in system.values())
 assert narrative.count('Señor Conejo:')==31 and 'Señor Tiburón' in narrative
 assert all(system[k]==v for k,v in NAMES.items()),[(k,system.get(k)) for k in NAMES]
 with iso.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  t=tree(m);get=lambda k:m[t[k][0]:t[k][0]+t[k][1]]
  pre='/PSP_GAME/USRDIR/';e=get('/PSP_GAME/SYSDIR/EBOOT.BIN')
  for i,old in OLD.items():
   new=old.replace(b'Usagi',b'Conejo');p=BANK+i*SLOT
   assert e[p:p+SLOT]==new.ljust(SLOT,b'\0')
   bit=10*(199+i-283);q=PACKED_WIDTH+bit//8
   assert (int.from_bytes(e[q:q+2],'little')>>(bit%8))&1023==width(e,new)
  assert not re.search(rb'(?<![A-Za-z])(?:Usagi|Sammy|Shark)(?![A-Za-z])',e,re.I)
  def check_start(b,dlc=False):
   s=dict(start(dec(b)));v=s['mitem.dat'];i=8+492*120
   assert v[i:i+8]==b'~@1036@~' and v[i+21:i+61]==DESC.replace(b'Usagi',b'Conejo').ljust(40,b'\0')
   v=s['magic.dat'];i=8+223*112+10
   assert v[i:i+8]==(b'~@1551@~' if dlc else b'~@0498@~')
   assert not any(re.search(rb'(?<![A-Za-z])(?:Usagi|Sammy|Shark)(?![A-Za-z])',s[k],re.I) for k in ('magic.dat','mitem.dat'))
  check_start(get(pre+'START_JP.LZS'))
  # Resolve the actual active dialogue-bank pointers; not merely grep ISO bytes.
  a,b=struct.unpack_from('<II',e,0x189adc);base=(a&0xffff)<<16|(b&0xffff)
  n=struct.unpack_from('<I',e,0x1897ec)[0]&0xffff
  assert base+128*n<=len(e) and e[base:base+3]==b'\x01\x7f\x1d'
  pack=get(pre+'SCRIPTPACK.DAT');tib=[]
  for name,o,z in pack_members(pack):
   if not name.startswith('talk'):continue
   for i,b in records(pack[o:o+z]):
    for r in re.finditer(rb'\x01\x7f\x1a([ -~]{3})\0',b):
     ix=sum((x-32)*95**(2-j) for j,x in enumerate(r[1]));assert ix<n
     v=e[base+128*ix:base+128*(ix+1)].split(b'\0')[0]
     if b'Tibur\xf0Cn' in v:tib.append([name,i,ix])
     assert not re.search(rb'(?<![A-Za-z])(?:Usagi|Sammy|Shark)(?![A-Za-z])',v,re.I)
  assert len(tib)>=6 and sum(x[0]=='talk04_jp.dat' and x[1]==940 for x in tib)>=4,tib
  # Lock visually approved physical variants and the two live-broadcast labels.
  verified=json.loads(ap.read_text());planes=list(scan(m,True))
  actual=[dict(member=d['member'],block=d['block'],texture=d['texture'],native_id=d['header'],sha256=sha(d['raw'])) for d in planes]
  assert actual==verified['plates'] and len(actual)==18
  pack=get(pre+'ANMPACK.DAT')
  for item in verified['broadcast']:
   name,o,z=next((name,o,z) for name,o,z in pack_members(pack) if name==item['member'])
   b=pack[o:o+z];bi,p,sz,h,tex,pal,uv=next(x for x in blocks(b) if x[0]==item['block'])
   a,w,hh,nb,_,_,flag=tex[item['texture']]
   assert sha(b[p+a:p+a+w*hh*nb//8])==item['sha256']
  h=sha(m)
 with zipfile.ZipFile(dp) as z:
  edat=[x for x in z.namelist() if x.upper().endswith('.EDAT')];assert len(edat)==18
  cache=set()
  for name in edat:
   b=z.read(name);h0=sha(b)
   if h0 not in cache:check_start(dict(nis(b))['start_jp.lzs'],True);cache.add(h0)
 report=dict(master_blob=gitsha(raw),iso_sha256=h,system_keys_verified=len(NAMES),referenced_tiburon_rows=tib,approved_nameplate_variants=18,broadcast_variants=2,dlc_files=len(edat),dlc_variants=len(cache),scope='Term-specific static regression gate; visual approvals recorded by hashes, no live runtime certification')
 P('QA_TERMINOLOGY.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
