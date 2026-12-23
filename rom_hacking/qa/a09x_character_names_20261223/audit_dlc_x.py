"""Verify unchanged A09W DLC deltas and audit safe character name/title limits."""
from probe import *
from pathlib import Path
from collections import Counter
def apply(a,d):return b''.join(d[db:db+n] if sb is None else a[sb:sb+n] for _,n,db,sb in spans(d))
A=zipfile.ZipFile(glob.glob('../inputs/*/*A09M_DLC*.zip')[0]);W=zipfile.ZipFile(glob.glob('../inputs/*A09W_DLC*.zip')[0]);m=__import__('json').loads(W.read('MANIFIESTO.json'));out=[];cache={}
for x in m['entries']:
 a=A.read(x['file']);d=W.read(x['patch']);assert hashlib.sha256(a).hexdigest()==x['source_sha256'];b=apply(a,d);h=hashlib.sha256(b).hexdigest();assert h==x['target_sha256']
 if h not in cache:
  data=dict(nis(b)); member=dict(start(dec(data['start_jp.lzs'])))
  raw=member['char.dat'];nr=struct.unpack_from('<I',raw)[0];stride=(len(raw)-8)//nr;assert len(raw)==8+nr*stride and stride in (246,258)
  stats=[]
  for offset,cap in [(0,21),(23,19)]:
   texts=[raw[8+i*stride+offset:8+i*stride+offset+23].split(b'\0')[0] for i in range(nr)]
   oversized=[s for s in texts if len(s)>=cap]
   bad=[i for i,s in enumerate(texts) if any(c>=128 for c in re.sub(rb'\xf0[\x40-\x7e]',b'',s))]
   stats.append({'offset':offset,'field_size':cap,'records':nr,'max_text_bytes':max(map(len,texts)),'oversize_records':len(oversized),'japanese_or_other_high_bytes':len(bad),'oversize_distinct':len(set(oversized))})
  cache[h]=stats
 out.append({'file':x['file'],'source_sha256':x['source_sha256'],'target_sha256':h,'patch_sha256':hashlib.sha256(d).hexdigest(),'fields':cache[h]})
assert len(out)==18;assert W.testzip() is None
__import__('json').dump({'package_base':'A09M','previous':'A09W','unchanged_deltas':True,'verified':out,'variants':len(cache)},open('QA_DLC_X.json','w'),indent=2)
print('Verified',len(out),'DLC;',len(cache),'variants');print(list(cache.values()))
