#!/usr/bin/env python3
"""Private diagnostic ISO alias: run each PMF via original boot movie route; never distribute fixtures."""
import sys,pathlib,mmap,struct,shutil,subprocess,time,concurrent.futures,json
R=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent));from audit_charhelp import iso_files
def run(num):
 name='AP_FIX'+num;iso=R.parent/(name+'.iso')
 shutil.copyfile(R.parent/'A09AP.iso',iso)
 with iso.open('r+b') as f,mmap.mmap(f.fileno(),0) as b:
  fs=iso_files(b);p,z=fs['/PSP_GAME/USRDIR/MOV00.PMF'];q,n=fs['/PSP_GAME/USRDIR/MOV'+num+'.PMF'];di=struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',z)+struct.pack('>I',z);d=b.find(di);assert d>=0 and b[d+31:d+40]==b'MOV00.PMF';b[d:d+16]=struct.pack('<I',q//2048)+struct.pack('>I',q//2048)+struct.pack('<I',n)+struct.pack('>I',n);assert iso_files(b)['/PSP_GAME/USRDIR/MOV00.PMF']==(q,n)
 frame=R/name/'frames';frame.mkdir(parents=True,exist_ok=True)
 logfile=R/name/'ppsspp.log';p=subprocess.Popen([str(R/'launch_pmf.sh'),name],stdout=(R/(name+'.log')).open('wb'),stderr=subprocess.STDOUT)
 try:
  time.sleep(3);(frame/'key').write_text('43 900000')
  deadline=time.monotonic()+900
  while time.monotonic()<deadline and p.poll() is None:
   if logfile.exists():
    log=logfile.read_text(errors='replace')
    if 'sceMpegFinish()' in log and 'Audio end reach.' in log:
     (frame/'shot').write_text('final');time.sleep(3)
     lines=[x for x in log.splitlines() if 'First timestamp:' in x or 'Audio end reach.' in x or 'sceMpegFinish()' in x]
     print(name,lines,flush=True);return {'movie':'MOV'+num+'.PMF','native_mpeg_end':True,'native_log':lines}
   time.sleep(2)
  return {'movie':'MOV'+num+'.PMF','native_mpeg_end':False,'reason':'timeout or exit'}
 finally:
  p.terminate()
  try:p.wait(timeout=5)
  except subprocess.TimeoutExpired:p.kill()
  iso.unlink()
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
  tasks={pool.submit(run,n):n for n in sys.argv[1:]}
  results=[]
  for f in concurrent.futures.as_completed(tasks):
   results.append(f.result());(R/'AP_PMF_FIXTURES_QA.json').write_text(json.dumps(results,indent=2)+'\n')
