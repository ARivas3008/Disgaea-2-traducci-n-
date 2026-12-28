#!/usr/bin/env python3
"""Fail future ISO builds if edited PMFs lose native sector layout, audio or displayed timeline."""
import argparse,hashlib,json,mmap,pathlib,re,subprocess,sys,tempfile,concurrent.futures
R=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(R/'prior'),str(R.parent)]
from audit_pmf import parse,getgroups
from audit_charhelp import iso_files
SECTOR=2048
if not __debug__: raise SystemExit("Do not run regression checks with python -O")
def sha(d):return hashlib.sha256(d).hexdigest()
def pts(path):
 p=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp','-of','csv=p=0',str(path)],capture_output=True,text=True,check=True)
 if p.stderr.strip():raise ValueError(p.stderr)
 return [int(x.split(',')[0]) for x in p.stdout.splitlines() if re.match(r'^\d+',x)]
def check(name,src,target):
 assert len(src)==len(target) and len(src)%SECTOR==0,(name,'size')
 assert src[:SECTOR]==target[:SECTOR],(name,'PSMF header')
 a=[src[i:i+SECTOR] for i in range(0,len(src),SECTOR)];b=[target[i:i+SECTOR] for i in range(0,len(target),SECTOR)]
 ga,na=getgroups(a);gb,nb=getgroups(b);assert na==nb and [(x['i'],x['end'],x['n']) for x in ga]==[(x['i'],x['end'],x['n']) for x in gb],(name,'GOP')
 audio=video=0
 for k,(x,y) in enumerate(zip(a[1:],b[1:]),1):
  assert x[:14]==y[:14],(name,k,'SCR')
  ps=list(parse(x));assert ps==list(parse(y)),(name,k,'packet geometry')
  for q,t,n in ps:
   if t==224:
    video+=1;assert x[q:q+9]==y[q:q+9],(name,k,'PES header')
    if x[q+7]&128:
     off=q+(19 if x[q+7]&64 else 14)
    else:off=q+9
    assert x[off:q+9+x[q+8]]==y[off:q+9+y[q+8]],(name,k,'PES optional header/padding')
   elif t==191:assert x[q:q+24]==y[q:q+24],(name,k,'GOP header')
   else:assert x[q:q+6+n]==y[q:q+6+n],(name,k,'non-video packet')
  if any(t==189 for _,t,_ in ps):
   assert x==y,(name,k,'audio sector');audio+=1
 with tempfile.TemporaryDirectory() as td:
  p=pathlib.Path(td);(p/'JP.pmf').write_bytes(src);(p/'target.pmf').write_bytes(target)
  j,k=pts(p/'JP.pmf'),pts(p/'target.pmf');assert len(j)==len(k)==na and j==k,(name,'decoded timeline')
 return dict(frames=na,groups=len(ga),video_pes=video,audio_sectors=audio,source_sha256=sha(src),target_sha256=sha(target),exact_decoded_timestamps=True,passed=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('target',type=pathlib.Path);p.add_argument('--report',type=pathlib.Path,required=True);args=p.parse_args()
 with args.source.open('rb') as a,args.target.open('rb') as b,mmap.mmap(a.fileno(),0,access=mmap.ACCESS_READ) as j,mmap.mmap(b.fileno(),0,access=mmap.ACCESS_READ) as k:
  ja,jb=iso_files(j),iso_files(k);paths=sorted(x for x in ja if x.endswith('.PMF'));assert len(paths)==9 and paths==sorted(x for x in jb if x.endswith('.PMF'))
  def run(path):
   a,n=ja[path];b,m=jb[path];q=check(path,j[a:a+n],k[b:b+m]);print(path,q['frames'],'PASS',flush=True);return path,q
  with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:res=dict(pool.map(run,paths))
  args.report.write_text(json.dumps({'source_sha256':sha(j),'target_sha256':sha(k),'movies':res},indent=2)+'\n')
if __name__=='__main__':main()
