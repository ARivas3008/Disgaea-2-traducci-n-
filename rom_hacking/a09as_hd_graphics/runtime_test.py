import os,subprocess,time,re,mmap,hashlib,json
from pathlib import Path
from PIL import Image
from native_b import dec
from iso9660 import iso_files
W=Path(__file__).resolve().parent
v='A09AS';d=W/'runtime'/v;d.mkdir(exist_ok=True);frames=d/'frames';frames.mkdir(exist_ok=True)
for f in frames.glob('*.ppm'):f.unlink()
with (W/(v+'.iso')).open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
 fs=iso_files(m);raws={}
 for k in ('START_JP.LZS','START_VM_JP.LZS'):
  a,n=fs['/PSP_GAME/USRDIR/'+k];raws[k]=dec(m[a:a+n])
console=open(d/'console2.log','w');proc=subprocess.Popen([str(W/'runtime/launch.sh'),v],stdout=console,stderr=subprocess.STDOUT,env=dict(os.environ,LP_NUM_THREADS='1'))
qa={'emulator':'PPSSPP 1.20.4 Linux, user supplied AppImage','native_ram':{},'title_confirmed':False}
try:
 for sec in range(74):
  time.sleep(1)
  if proc.poll() is not None:print('exit',proc.returncode,flush=True);break
  # Native PSP RAM mapped as a shared 32 MiB region.
  try:
   maps=Path(f'/proc/{proc.pid}/maps').read_text()
   for l in maps.splitlines():
    mt=re.match(r'([a-f0-9]+)-([a-f0-9]+) rw-s 00204000 .*ppsspp.*ram',l)
    if not mt:continue
    a,b=int(mt[1],16),int(mt[2],16)
    if b-a!=0x2000000:continue
    with open(f'/proc/{proc.pid}/mem','rb',buffering=0) as m:ram=os.pread(m.fileno(),b-a,a)
    for k,raw in raws.items():
     if k in qa['native_ram']:continue
     p=ram.find(raw[:80])
     if p>=0 and ram[p:p+len(raw)]==raw:
      qa['native_ram'][k]={'byte_exact':True,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'sec':sec};print('RAM',k,flush=True)
    break
  except (OSError,FileNotFoundError):pass
  if sec in (8,12,18,24,35): (frames/'key').write_text('29 150') # Z, PPSSPP confirm/skip
  if sec in (10,15,20,30,40,50,60,70): (frames/'shot').write_text('sec'+str(sec))
  if sec in (10,20,30,40,50,60,70):print('second',sec,'frames',len(list(frames.glob('*.ppm'))),flush=True)
  if (frames/'sec40.ppm').exists() and len(qa['native_ram'])>=1:break
finally:
 if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
 console.close()
 for p in frames.glob('*.ppm'):
  try:Image.open(p).save(p.with_suffix('.png'))
  except:pass
 qa['boot_log']= 'Booted ' in (d/'console2.log').read_text();(W/'out/A09AS_RUNTIME_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa,flush=True)
