#!/usr/bin/env python3
"""Compare the full decoded frame timeline and frame count of all user-local PMF versions."""
import pathlib,subprocess,concurrent.futures,json,re,hashlib,collections
R=pathlib.Path(__file__).resolve().parent
files=sorted(R.glob('AP_*.PMF'));assert len(files)==9

def probe(path):
 p=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp,pict_type','-of','csv=p=0',str(path)],capture_output=True,text=True,check=True);assert not p.stderr,p.stderr[:500];s=[x.split(',') for x in p.stdout.splitlines() if re.match(r'^\d+,',x)];return [int(x[0]) for x in s],collections.Counter(x[1] for x in s)
def run(file):
 name=file.name[3:];j,jtypes=probe(R/('JP_'+name+'.mpg'));a,atypes=probe(R/('A09AO_'+name+'.mpg'));b,btypes=probe(file);assert len(j)==len(a)==len(b),(name,len(j),len(a),len(b));q={'frames':len(j),'jp_vs_ao_pts_mismatches':sum(x!=y for x,y in zip(j,a)),'jp_vs_ap_pts_mismatches':sum(x!=y for x,y in zip(j,b)),'ao_vs_ap_pts_mismatches':sum(x!=y for x,y in zip(a,b)),'noncanonical_jp':sum(x!=90000+3003*i for i,x in enumerate(j)),'noncanonical_ao':sum(x!=90000+3003*i for i,x in enumerate(a)),'noncanonical_ap':sum(x!=90000+3003*i for i,x in enumerate(b)),'first_pts':b[0],'last_pts':b[-1],'monotonic_ap':all(x<y for x,y in zip(b,b[1:])),'pts_delta_max_ticks':max(abs(x-y) for x,y in zip(j,b)),'b_frames_jp':jtypes['B'],'b_frames_before':atypes['B'],'b_frames_after':btypes['B']};print(name,q,flush=True);return name,q
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:res=dict(pool.map(run,files))
(R/'timeline.json').write_text(json.dumps(res,indent=2)+'\n')
