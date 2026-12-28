#!/usr/bin/env python3
"""Correct PTS packet/AU alignment where full decode reports a changed frame timeline."""
from repair_all import *
from dynamic_fit import adaptive_fill
def probe(path):
 p=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp','-of','csv=p=0',str(path)],capture_output=True,text=True,check=True);assert not p.stderr
 return [int(x.split(',')[0]) for x in p.stdout.splitlines() if re.match(r'^\d+',x)]
def do_group(name,g,jp,ap,ao,ag):
 seg,_=segments(jp,g);offset=0;cuts=[]
 for i,q in g['slots']:
  z=jp[i]
  if z[q+7]&0x80:cuts.append(offset)
  offset+=int.from_bytes(z[q+4:q+6],'big')-3-z[q+8]
 cuts.append(offset);assert len(cuts)==len(seg)+1 and cuts[0]==0
 # Artificial native-size distribution makes timestamp payload start exactly at the AU start.
 budgets=[b-a for a,b in zip(cuts,cuts[1:])];sizes=[]
 for (a,b),budget in zip(seg,budgets):
  # equal weights are sufficient; all extra bytes are filler NALs
  sizes += [budget//(b-a)]*(b-a-1)+[budget-budget//(b-a)*(b-a-1)]
 w,h=(144,80) if name=='ICON1.PMF' else (480,272)
 cur=frames(ao,ag);ff=[strip_filler(x) for x in cur];raw=None;crf=None
 # Prefer original anchor times, then allow correctly bound alternate AUs.
 mapped=seg;fit=fill_frames(ff,sizes,seg,{a:0 for a,b in seg})
 if fit is None:
  ad=adaptive_fill(ff,sizes,seg,12)
  if ad:fit=ad[:2];mapped=ad[2]
 if fit is None:
  raw=decode(cur,w,h,g['n'])
  for crf in [16,19,22,25,28,31,34,37,40,43,46,49,52]:
   ff=[strip_filler(x) for x in encode(raw,w,h,g['n'],crf)]
   fit=fill_frames(ff,sizes,seg,{a:0 for a,b in seg});mapped=seg
   if fit is not None:break
   ad=adaptive_fill(ff,sizes,seg,12)
   if ad:fit=ad[:2];mapped=ad[2];break
 assert fit is not None,(name,g['frame'],budgets)
 f,pads=fit;payload=b''.join(f);assert len(payload)==g['orgsize']
 offsets=[sum(map(len,f[:a])) for a,b in mapped];assert offsets==cuts[:-1]
 amap={(i,q):90000+3003*(g['frame']+a) for (i,q,t),(a,b) in zip(anchor(jp,g),mapped)}
 p=0
 for i,q in g['slots']:
  z=jp[i];off=q+9+z[q+8];end=q+6+int.from_bytes(z[q+4:q+6],'big');n=end-off
  v=bytearray(z[:off]+payload[p:p+n]+z[end:]);p+=n
  if z[q+7]&0x80:
   t=amap[i,q];old=pts(z[q+9:q+14]);assert t>=scr(z) or old<scr(z)
   v[q+9:q+14]=packpts(t,3 if z[q+7]&0x40 else 2)
   if z[q+7]&0x40:v[q+14:q+19]=packpts(t,1)
  ap[i]=bytes(v)
 i=g['i'];q=g['bf']+6;v=bytearray(ap[i])
 for j,x in enumerate(f):
  k=q+18+j*4;n=int.from_bytes(v[k:k+4],'big');v[k:k+4]=((n&0xff800000)|len(x)).to_bytes(4,'big')
 ap[i]=bytes(v)
 before=raw if raw is not None else decode(cur,w,h,g['n']);after=decode(f,w,h,g['n']);psnr=quality(before,after)
 return {'frame':g['frame'],'frames':g['n'],'crf':crf,'psnr_db':psnr,'decoded_frame_bytes_equal':before==after,'mode':'exact_AU_start','pts_anchor_changes':sum(a!=b for (a,_),(b,_) in zip(seg,mapped)),'max_pts_anchor_shift_frames':max(abs(a-b) for (a,_),(b,_) in zip(seg,mapped))}
def main():
 rep=json.loads((R/'repair_report.json').read_text()); timeline=json.loads((R/'timeline.json').read_text());out={}
 with open(R.parent/'JP.iso','rb') as f,open(R.parent/'A09AO.iso','rb') as h,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as n:
  for path,(p,z) in iso_files(m).items():
   if not path.endswith('.PMF'):continue
   name=path.rsplit('/',1)[1];dest=R/('AP_'+name)
   if not timeline[name]['jp_vs_ap_pts_mismatches']:continue
   jp=split(m[p:p+z]);ao=split(n[p:p+z]);ap=split(dest.read_bytes());gs,_=getgroups(jp);ags,_=getgroups(ao)
   ref=probe(R/('JP_'+name+'.mpg'));old=probe(dest);ids={j for j,(x,y) in enumerate(zip(ref,old)) if x!=y}
   changes=[]
   for g,ag in zip(gs,ags):
    if not any(g['frame']<=i<g['frame']+g['n'] for i in ids):continue
    q=do_group(name,g,jp,ap,ao,ag);changes.append(q);print(name,q,flush=True)
   for a,b in zip(jp[1:],ap[1:]):
    assert list(parse(a))==list(parse(b)) and a[:14]==b[:14]
    if any(t==189 for _,t,_ in parse(a)):assert a==b
   data=b''.join(ap);dest.write_bytes(data);new=probe(dest);print('AFTER',name,sum(x!=y for x,y in zip(ref,new)),flush=True)
   assert len(new)==len(ref)
   out[name]={'corrected_groups':changes,'remaining_mismatch':sum(x!=y for x,y in zip(ref,new)),'sha256':sha(data)}
   (R/'timeline_fix_report.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
