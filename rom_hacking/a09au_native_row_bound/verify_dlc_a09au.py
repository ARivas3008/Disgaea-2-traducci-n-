"""Private diagnostic fixtures: load each corrected DLC START using the original game's ISO loader.
No DLC is activated by this fixture; test proves only native decompression.
No fixture ISO or memory dump is retained in published repository."""
import os,struct,sys,time,subprocess,mmap,zipfile,json,hashlib,re
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from iso9660 import iso_files
from native_b import nis,dec,start
def sha(x):return hashlib.sha256(x).hexdigest()
parent=R/'A09AU.iso';f=parent.open('rb');iso=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
fs=iso_files(iso);p,sz=fs['/PSP_GAME/USRDIR/START_JP.LZS']
needle=struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',sz)+struct.pack('>I',sz);dr=iso.find(needle);assert dr>=0 and iso.find(needle,dr+1)<0
qa={};jobs={}
with zipfile.ZipFile(R/'out/Disgaea2_A09AU_DLC_ES_18_EDAT.zip') as z:
 for i in (0,5,9,13,17):
  v=f'DLC_NATIVE_{i:02}';archive=dict(nis(z.read(f'DL_JP_{i:02}.EDAT')))['start_jp.lzs'];raw=dec(archive);q=R/(v+'.iso')
  subprocess.run(['cp','--reflink=auto',str(parent),str(q)],check=True)
  with q.open('r+b') as out:
   out.seek(0,2);loc=(out.tell()+2047)//2048*2048;out.seek(loc);out.write(archive);end=(out.tell()+2047)//2048*2048;out.truncate(end)
   out.seek(dr);out.write(struct.pack('<I',loc//2048)+struct.pack('>I',loc//2048)+struct.pack('<I',len(archive))+struct.pack('>I',len(archive)))
   for x in (16*2048+80,):
    out.seek(x);out.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
  d=R/'runtime'/v;d.mkdir(exist_ok=True)
  env=dict(os.environ,LP_NUM_THREADS='1')
  proc=subprocess.Popen([str(R/'runtime/launch.sh'),v],stdout=open(d/'console.log','w'),stderr=subprocess.STDOUT,env=env)
  jobs[v]=(proc,raw,q)
  print(v,'test fixture boot',len(raw),flush=True)
def sample(proc):
 maps=Path(f'/proc/{proc.pid}/maps').read_text()
 for l in maps.splitlines():
  m=re.match(r'([a-f0-9]+)-([a-f0-9]+) rw-s 00204000 .*ppsspp.*ram',l)
  if m:
   a,b=int(m[1],16),int(m[2],16)
   if b-a==0x2000000:
    with open(f'/proc/{proc.pid}/mem','rb',buffering=0) as f:return os.pread(f.fileno(),b-a,a)
 return None
try:
 for sec in range(60):
  time.sleep(1)
  for v,(proc,raw,q) in list(jobs.items()):
   try:b=sample(proc)
   except (FileNotFoundError,OSError,ProcessLookupError):continue
   if b is None:continue
   a=b.find(raw[:80])
   if a<0 or a+len(raw)>len(b):continue
   runtime=b[a:a+len(raw)]
   if runtime!=raw:continue # wait for complete decoder output
   qa[v]={'mode':'DLC START substituted into private diagnostic ISO, original native loader; no DLC game activation','decoded_bytes':len(raw),'raw_sha256':sha(raw),'runtime_sha256':sha(runtime),'runtime_ram_offset':hex(a),'byte_exact':True,'seconds_after_all_launch':sec}
   print(v,'NATIVE BYTE EXACT',len(raw),flush=True)
   proc.terminate();proc.wait(timeout=10);q.unlink();del jobs[v]
  if not jobs:break
finally:
 for v,(proc,raw,q) in jobs.items():
  qa[v]={'byte_exact':False,'status':'not observed within timeout'};proc.terminate();proc.wait(timeout=10);q.unlink()
 (R/'out/A09AU_DLC_NATIVE_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
 print(json.dumps(qa,indent=2),flush=True)



