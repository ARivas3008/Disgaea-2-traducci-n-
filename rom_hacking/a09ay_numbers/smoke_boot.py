"""Boot normal uninstrumented candidate. Capture only private local screenshot."""
import pathlib,os,subprocess,time
W=pathlib.Path(__file__).resolve().parent.parent
d=W/'runtime/A09AY';frames=d/'frames';frames.mkdir(exist_ok=True,parents=True)
log=d/'console.log'
p=subprocess.Popen([str(W/'runtime/launch.sh'),'A09AY'],stdout=log.open('w'),stderr=subprocess.STDOUT,env=dict(os.environ,LP_NUM_THREADS='1'))
try:
 for s in range(75):
  time.sleep(1)
  if p.poll()!=None:raise RuntimeError(p.returncode)
  if s in (6,10,14,18,24,30,36,42,48,54,60): (frames/'key').write_text('29 180')
  if s in (10,18,26,40,55,70): (frames/'shot').write_text('boot'+str(s))
  if s%5==0:print(s,flush=True)
finally:
 if p.poll()==None:p.terminate()
 p.wait(timeout=10)
print(log.read_text()[-1500:],flush=True)
