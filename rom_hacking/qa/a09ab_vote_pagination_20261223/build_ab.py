"""Build A09AB cumulatively from original JP; only vote transforms and safe text reflow."""
from fix_vote import *
from native_b import start,nis
from reflow import reflow
from collections import Counter
def diff_runs(a,b,off):
 assert len(a)==len(b);lo=None
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y and lo is None:lo=i
  elif x==y and lo is not None:
   yield off+lo,b[lo:i];lo=None
 if lo is not None:yield off+lo,b[lo:]
def main(src,old,out):
 with src.open('rb') as f,old.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  assert sha(s)==JP and sha(d)==PATCH
  v=Virtual(d,s);tree=v.tree();changes=[];report={}
  ap='/PSP_GAME/USRDIR/ANMPACK.DAT';a,n=tree[ap];o=a+52611072;blob=v.read(o,17158);new,log=fix_vote(blob);changes.append((o,new));report['vote_transforms']=log
  stpath='/PSP_GAME/USRDIR/START_JP.LZS';o,n=tree[stpath];blob=v.read(o,n);raw=dec(blob);st=dict(start(raw));fn,ft=st['fontB.fnt'],st['fontB.ftd'];talk=st['talk00.dat'];new,log=reflow(talk,fn,ft)
  assert len(new)==len(talk) and raw.count(talk)==1;p=raw.index(talk);newraw=raw[:p]+new+raw[p+len(talk):];assert dict(start(newraw))=={**st,'talk00.dat':new}
  print('START',len(log),Counter(t['type'] for t in log),flush=True)
  if log:changes.append((o,exact_encode(blob,newraw)))
  rep={'talk00.dat':log}
  spath='/PSP_GAME/USRDIR/SCRIPTPACK.DAT';o,n=tree[spath];blob=v.read(o,n);mem=dict(nis(blob));num=struct.unpack_from('<I',blob,12)[0]
  for i in range(num):
   p=16+44*i;name=blob[p:p+32].split(b'\0')[0].decode('ascii');off,size=struct.unpack_from('<II',blob,p+32)
   if not name.startswith('talk') or not name.endswith('.dat'):continue
   talk=mem[name];assert blob[off:off+size]==talk;new,log=reflow(talk,fn,ft);assert len(new)==size
   if log:changes.extend(diff_runs(talk,new,o+off))
   rep[name]=log;print(name,len(log),Counter(t['type'] for t in log),flush=True)
  report['ISO_reflow']=rep;report['ISO_reflow_count']=sum(map(len,rep.values()));report['ISO_page_orphans']=sum(x['type']=='page_orphan' for y in rep.values() for x in y)
  changes.sort();assert all(a+len(b)<=c for (a,b),(c,_) in zip(changes,changes[1:]))
  report.update(compose(v,changes,out));report.update({'only_members_changed':[ap,stpath,spath],'audio_banks_unchanged':True,'EBOOT_unchanged':True,'runtime_certified':False})
  (P/'QA_ISO_AB.json').write_text(json.dumps(report,indent=2)+'\n');print({k:x for k,x in report.items() if k not in ['vote_transforms','ISO_reflow']},flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
