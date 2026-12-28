import sys,pathlib,struct,json,hashlib,collections
R=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(R/'prior'));from audit_pmf import parse,getgroups
sys.path.insert(0,str(R.parent));from audit_charhelp import iso_files
import mmap
from repair_pmf import pts,split,frames,segments,fill_frames
out={}
with open(R.parent/'JP.iso','rb') as f,open(R.parent/'A09AO.iso','rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as n:
 for k,(p,z) in iso_files(m).items():
  if not k.endswith('.PMF'):continue
  x=m[p:p+z];y=n[p:p+z];a,b=split(x),split(y);name=k.rsplit('/',1)[1];q={};out[name]=q
  q['header_identical']=a[0]==b[0];q['scr_changed']=sum(x[:14]!=y[:14] for x,y in zip(a[1:],b[1:]));ag,ac=getgroups(a);bg,bc=getgroups(b);q.update(groups=len(ag),frames=ac,groups_es=len(bg),frames_es=bc);assert [(v['i'],v['end'],v['n']) for v in ag]==[(v['i'],v['end'],v['n']) for v in bg]
  q['audio_sectors']=sum(any(t==189 for _,t,_ in parse(s)) for s in a[1:]);q['audio_changed']=sum(any(t==189 for _,t,_ in parse(s)) and s!=v for s,v in zip(a[1:],b[1:]));q['native_video_pes']=sum(len(v['slots']) for v in ag);q['es_video_pes']=sum(len(v['slots']) for v in bg);q['layout_changed_sectors']=sum(list(parse(s))!=list(parse(v)) for s,v in zip(a[1:],b[1:]));q['gops']=[]
  for j,h in zip(ag,bg):
   diff=[i for i in range(j['i'],j['end']) if list(parse(a[i]))!=list(parse(b[i]))];
   # Compare PTS anchor positions, not DTS which can legitimately change with B-frame-free H264.
   def anchors(s,g):return [(i,o,pts(s[i][o+9:o+14])) for i,o in g['slots'] if s[i][o+7]&0x80]
   q['gops'].append({'frame':j['frame'],'frames':j['n'],'start_sector':j['i'],'layout_changed_sectors':len(diff),'pts_anchors_identical':anchors(a,j)==anchors(b,h),'native_pes':len(j['slots']),'es_pes':len(h['slots']),'bytes_native':j['orgsize'],'bytes_es':h['orgsize']})
  bad=[v for v in q['gops'] if v['layout_changed_sectors'] or not v['pts_anchors_identical']];q['affected_gops']=len(bad);q['first_affected_frame']=bad[0]['frame'] if bad else None
  print(name,{k:v for k,v in q.items() if k!='gops'},flush=True)
(R/'structure.json').write_text(json.dumps(out,indent=2))
