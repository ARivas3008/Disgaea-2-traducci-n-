import sys,mmap,hashlib,struct,json,subprocess,concurrent.futures,pathlib,os,collections
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]));from audit_charhelp import iso_files
R=pathlib.Path(__file__).resolve().parent; tasks=[]
for v in ['JP','A09AO']:
 with open(R.parent/(v+'.iso'),'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  for name,(p,z) in iso_files(m).items():
   if not name.endswith('.PMF'):continue
   b=m[p:p+z];h=struct.unpack_from('>II',b,8);assert h[0]==2048;file=R/(v+'_'+name.split('/')[-1]+'.mpg');file.write_bytes(b[h[0]:h[0]+h[1]]);tasks.append((v,name,file,hashlib.sha256(b).hexdigest(),b[:2048].hex(),z,h))
def probe(a):
 v,name,file,sha,head,z,h=a
 cmd=['ffprobe','-v','warning','-count_frames','-show_streams','-show_format','-of','json',str(file)]
 pp=subprocess.run(cmd,capture_output=True,text=True);q=json.loads(pp.stdout) if pp.stdout else {};er=pp.stderr.splitlines();res={'version':v,'name':name,'sha256':sha,'header_sha':hashlib.sha256(bytes.fromhex(head)).hexdigest(),'size':z,'offset':h[0],'stream_size':h[1],'duration_header_ticks':int.from_bytes(bytes.fromhex(head)[0x5c:0x60],'big'),'streams':[{k:s.get(k) for k in ['codec_name','codec_type','start_pts','start_time','duration_ts','duration','r_frame_rate','avg_frame_rate','time_base','nb_read_frames','width','height']} for s in q.get('streams',[])],'format_duration':q.get('format',{}).get('duration'),'returncode':pp.returncode,'warnings_count':len(er),'warnings_sample':er[:15]};print(v,name,res['streams'],res['warnings_count'],flush=True);return res
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(probe,tasks))
(R/'probe.json').write_text(json.dumps(rows,indent=2)+'\n')
