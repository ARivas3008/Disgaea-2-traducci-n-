#!/usr/bin/env python3
"""Check repaired compressed streams against A09AM intended content and A09AL approved source."""
import hashlib,struct,json,zipfile,mmap,sys
from pathlib import Path
from audit_charhelp import iso_files,get
from native_b import nis,start,dec
from build_a09an import assert_nonoverlap
R=Path(__file__).resolve().parent
sha=lambda x:hashlib.sha256(x).hexdigest()
def readstart(v):
 with (R/(v+'.iso')).open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  return get(m,iso_files(m),'/PSP_GAME/USRDIR/START_JP.LZS')
a,b=readstart('A09AM'),readstart('A09AN');assert_nonoverlap(b);assert dec(a)==dec(b)
base=dict(start(dec(readstart('A09AL'))));an=dict(start(dec(b)));assert {k for k in base if base[k]!=an[k]}=={'talk00.dat','InProgramTxtDB.dat'}
result={'AM_raw_identical_AN':True,'AN_native_compat_no_overlaps':True,'AN_decompressed_sha256':sha(dec(b)),'iso_members_changed':sorted(k for k in base if base[k]!=an[k]),'dlc':[]}
with zipfile.ZipFile(R/'out/Disgaea2_A09AM_DLC_ES_18_EDAT.zip') as am,zipfile.ZipFile(R/'out/Disgaea2_A09AN_DLC_ES_18_EDAT.zip') as an:
 assert am.namelist()==an.namelist() and len(an.namelist())==18 and an.testzip() is None
 seen={}
 for name in an.namelist():
  x,y=dict(nis(am.read(name))),dict(nis(an.read(name)));z=dict(nis((R/'dlc_ag'/name).read_bytes()))
  assert set(x)==set(y)==set(z)
  assert all(x[k]==y[k]==z[k] for k in y if k!='start_jp.lzs')
  a,b=x['start_jp.lzs'],y['start_jp.lzs'];key=sha(b)
  if key not in seen:
   assert_nonoverlap(b);ra,rb=dec(a),dec(b);assert ra==rb
   base,ans=dict(start(dec(z['start_jp.lzs']))),dict(start(rb))
   assert set(base)==set(ans);changed=sorted(k for k in base if base[k]!=ans[k]);assert changed==['talk00.dat']
   seen[key]={'raw_sha256':sha(rb),'start_sha256':key,'compressed_size':len(b),'raw_size':len(rb),'members_changed_since_A09AG':changed,'no_overlaps':True,'all_other_archive_entries_identical':True}
  result['dlc'].append({'name':name,**seen[key]})
 result['unique_DLC_variants']=len(seen)
 print(json.dumps(result,indent=2));(R/'out/A09AN_COMPAT_QA.json').write_text(json.dumps(result,indent=2)+'\n')
