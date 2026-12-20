#!/usr/bin/env python3
from repair_alignment import *
a=zipfile.ZipFile(next(Path('inputs').glob('*A09G*zip')));b=zipfile.ZipFile(next(Path('inputs').glob('*A09J*zip')))
out=Path('/mnt/data/Disgaea2_A09K_DLC_ES_18_EDAT.zip');cache={};report=[];details={}
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for n in b.namelist():
  q=b.read(n)
  if not n.endswith('EDAT'):z.writestr(n,q);continue
  p=a.read(n);ph=sha(p);qh=sha(q);key=(ph,qh)
  if key not in cache:
   x=dict(nis(p));y=dict(nis(q))
   assert set(x)==set(y) and all(x[k]==y[k] for k in x if k!='start_jp.lzs')
   packed,info=align_start(x['start_jp.lzs'],y['start_jp.lzs'])
   data=nis_replace(q,{'start_jp.lzs':packed},True)
   assert dict(nis(data))=={**y,'start_jp.lzs':packed}
   assert info['pad']==31 and not info['unaligned_after']
   cache[key]=data;details[qh]=info
   print('PASS',n,info['pad'],len(info['unaligned_before']),'restored',flush=True)
  data=cache[key];z.writestr(n,data);report.append(dict(file=n,A09J_sha256=qh,A09K_sha256=sha(data)))
assert len(report)==18 and len(cache)==5
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and all(sha(z.read(x['file']))==x['A09K_sha256'] for x in report)
r=dict(dlc_files=report,unique_variants=5,variant_alignment=details,zip_sha256=sha(out.read_bytes()),zip_bytes=out.stat().st_size)
Path('QA_DLC_ALIGNMENT.json').write_text(json.dumps(r,indent=2));print('PASS DLC ZIP',r['zip_sha256'],flush=True)
