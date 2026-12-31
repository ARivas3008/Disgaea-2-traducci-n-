"""Read all TALK tables of authenticated parent and candidate, count physical native row lengths.
Scope: known static glyph rows, not dynamic substitution lengths. No script text exported."""
import collections,mmap,zipfile,json,hashlib
from pathlib import Path
from profile import groups,records,classify,inline,tw
from verify_a09au import data,row
from native_b import start,dec,nis
def assess(raw,e):
 c=collections.Counter();p=collections.Counter()
 for ev,r in records(raw):
  for g in groups(r):
   rr=[]
   for m in g:
    try:rr.append(row(m,e))
    except (ValueError,KeyError):rr.append((None,'unknown'))
   category=classify(r,g,rr)
   for m,(a,k) in zip(g,rr):
    if a is None:
     p['opaque_rows']+=1;p['max_opaque_marker_bytes']=max(p['max_opaque_marker_bytes'],len(m[0])-1);continue
    n=len(inline(a))+1
    if category=='prose':
     c['rows']+=1;c['max_native_bytes_with_nul']=max(c['max_native_bytes_with_nul'],n);c['max_px']=max(c['max_px'],tw(a,k));c['over_101']+=n>101;c['over_111']+=n>111
    else:
     p['known_rows']+=1;p['max_native_bytes_with_nul']=max(p['max_native_bytes_with_nul'],n);p['over_101']+=n>101;p['over_111']+=n>111
 return dict(c),dict(p)
def agg(arr):
 res={}
 for samples,key in [(0,'prose'),(1,'protected')]:
  s=collections.Counter()
  for pair in arr:
   for k,v in pair[samples].items():
    if k.startswith('max_'):s[k]=max(s[k],v)
    else:s[k]+=v
  res[key]=dict(s)
 return res
q={}
for v,zipname in [('A09AT','A09AT_DLC.zip'),('A09AU','out/Disgaea2_A09AU_DLC_ES_18_EDAT.zip')]:
 with open(v+'.iso','rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:e,t=data(m)
 pr=[assess(b,e) for b in t.values()]
 with zipfile.ZipFile(zipname) as z:
  dic={}
  for k in z.namelist():
   b=dict(start(dec(dict(nis(z.read(k)))['start_jp.lzs'])))['talk00.dat'];h=hashlib.sha256(b).hexdigest()
   if h not in dic:dic[h]=assess(b,e)
 q[v]={'ISO':agg(pr),'DLC_unique_TALK_variants':agg(list(dic.values()))}
 print(v,q[v],flush=True)
for key in ('ISO','DLC_unique_TALK_variants'):
 assert q['A09AU'][key]['prose']['over_101']==q['A09AU'][key]['prose']['over_111']==0
 assert q['A09AU'][key]['protected'].get('over_111',0)==0
Path('out/A09AU_NATIVE_ROWS_AUDIT.json').write_text(json.dumps(q,indent=2)+'\n')
