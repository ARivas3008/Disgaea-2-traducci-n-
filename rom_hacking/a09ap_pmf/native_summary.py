"""Summarize observed PPSSPP MPEG header/end logs; test ISO alias is diagnostic only."""
import pathlib,re,json
R=pathlib.Path(__file__).resolve().parent;rt=R.parent/'runtime'
out={}
for num in range(8):
 name=f'MOV{num:02d}.PMF';v='A09AP' if num==0 else f'AP_FIX{num:02d}'
 p=rt/v/'ppsspp.log'
 if not p.exists():continue
 log=p.read_text(errors='replace');start=re.findall(r'First timestamp: (\d+), Last timestamp: (\d+)',log);end=re.findall(r'Audio end reach\. pts: (\d+) dts: (\d+)',log)
 if not start:continue
 a,b=map(int,start[-1]);q={'route':'unaltered opening' if num==0 else 'diagnostic ISO directory alias to opening route','header_first_pts':a,'header_last_pts':b,'mpeg_error_lines':len(re.findall(r'E\[MPEG\]',log)),'finish':bool(end and 'sceMpegFinish()' in log)}
 if end:
  c,d=map(int,end[-1]);q.update(audio_end_pts=c,audio_end_dts=d,audio_end_minus_header_ticks=c-b)
 out[name]=q
(R/'native_runtime.json').write_text(json.dumps(out,indent=2)+'\n')
print([(n,v['finish'],v['mpeg_error_lines']) for n,v in out.items()])
