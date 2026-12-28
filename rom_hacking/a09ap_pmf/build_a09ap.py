#!/usr/bin/env python3
"""Accumulate all validated PMF fixes on A09AO; patch original Japanese ISO."""
import pathlib,sys,hashlib,mmap,json,bisect,collections
R=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent));from build_a09ak import windows,sha,JP_SHA
from build_a09an import encode_window
from audit_charhelp import iso_files
sys.path.insert(0,str(R/'prior'));from audit_pmf import parse,getgroups
AO='9722e1bce7f5d936204057b9aca8b736100dbd63546d060a0a37cdc2d8d4166e'
OUT=R.parent/'out';N='Disgaea2_RC13D_P21_A09AP_FULL_ISO_Experimental.xdelta'
BASE=OUT/'Disgaea2_RC13D_P21_A09AO_FULL_ISO_Experimental.xdelta'
def compose(d,changes):
 starts=[x[0] for x in changes];ends=[x[1] for x in changes];out=bytearray(d[:5])
 for win in windows(d):
  ps=[]
  for t,n,o,s in win:
   q=t+n;cur=t
   def old(a,b):
    if b>a:ps.append(('add',b-a,d[o+a-t:o+b-t]) if o is not None else ('copy',b-a,s+a-t))
   j=bisect.bisect_right(ends,t)
   while j<len(changes) and starts[j]<q:
    a,z,v=changes[j];l=max(t,a);r=min(q,z);old(cur,l)
    ps.append(('copy',r-l,l) if v is None else ('add',r-l,v[l-a:r-a]));cur=r;j+=1
   old(cur,q)
  out+=encode_window(ps)
 return bytes(out)
def main():
 timeline=json.loads((R/'timeline.json').read_text());assert len(timeline)==9 and all(v['jp_vs_ap_pts_mismatches']==0 for v in timeline.values()),timeline
 d=BASE.read_bytes();assert sha(d).startswith('57eda702')
 with open(R.parent/'JP.iso','rb') as f,open(R.parent/'A09AO.iso','rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as jp,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as ao:
  assert sha(jp)==JP_SHA and sha(ao)==AO
  fs=iso_files(ao);changes=[];movies={};last=0
  with open(R.parent/'A09AP.iso','wb') as dest:
   for path,(p,z) in sorted(fs.items(),key=lambda i:i[1][0]):
    if not path.endswith('.PMF'):continue
    name=path.rsplit('/',1)[1];b=(R/('AP_'+name)).read_bytes();assert len(b)==z and iso_files(jp)[path]==(p,z)
    a=ao[p:p+z];j=jp[p:p+z];assert b[:2048]==j[:2048]==a[:2048]
    dest.write(ao[last:p]);dest.write(b);last=p+z
    audio=0;video=0;sectors=0;changed=0;run=None
    for i in range(2048,z,2048):
     v=b[i:i+2048];x=j[i:i+2048];y=a[i:i+2048];assert list(parse(x))==list(parse(v)) and x[:14]==v[:14]
     if any(t==189 for _,t,_ in parse(x)):assert x==v==y;audio+=1
     video+=sum(t==224 for _,t,_ in parse(x))
     if v==y:run=None;continue
     sectors+=1;k=v==x
     if run is not None and run[1]==p+i and (run[2] is None)==k:
      run[1]+=2048
      if not k:run[2].extend(v)
     else:
      run=[p+i,p+i+2048,None if k else bytearray(v)];changes.append(run)
    movies[name]={'path':path,'offset':p,'size':z,'sha256':sha(b),'changed_sectors':sectors,'audio_sectors_untouched':audio,'native_video_pes':video,'timeline':timeline[name]}
   dest.write(ao[last:])
  changes=[(a,z,bytes(v) if v is not None else None) for a,z,v in changes];assert len(movies)==9
  print('overlays',len(changes),'literal bytes',sum(len(v) for a,z,v in changes if v is not None),flush=True)
  patch=compose(d,changes);(OUT/N).write_bytes(patch)
  with open(R.parent/'A09AP.iso','rb') as k,mmap.mmap(k.fileno(),0,access=mmap.ACCESS_READ) as exp:
   assert len(exp)==len(ao) and iso_files(exp)==fs;tot=0;hh=hashlib.sha256()
   for win in windows(patch):
    for t,n,o,s in win:
     actual=patch[o:o+n] if o is not None else jp[s:s+n];assert t==tot and actual==exp[t:t+n],(t,n);tot+=n;hh.update(actual)
   assert tot==len(exp) and hh.hexdigest()==sha(exp)
   # Whole ISO independently verified; scope is exactly 9 files.
   qa={'version':'A09AP','source_sha256':JP_SHA,'parent_iso_sha256':AO,'parent_delta_sha256':sha(d),'target_iso_sha256':hh.hexdigest(),'xdelta_sha256':sha(patch),'xdelta_size':len(patch),'iso_size':tot,'all_non_pmf_bytes_identical':True,'iso_directory_unchanged':True,'pmf':movies,'changed_groups':233,'audio_sectors_untouched':sum(x['audio_sectors_untouched'] for x in movies.values()),'total_frames':sum(x['timeline']['frames'] for x in movies.values())}
  (OUT/'A09AP_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps({k:v for k,v in qa.items() if k!='pmf'}),flush=True)
if __name__=='__main__':main()
