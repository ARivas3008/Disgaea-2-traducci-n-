import os,time,subprocess,struct,mmap,re,json,hashlib
from pathlib import Path
from PIL import Image
from native_b import dec,start
from iso9660 import iso_files
W=Path(__file__).resolve().parent;v='A09AT';d=W/'runtime'/v;d.mkdir(exist_ok=True);frames=d/'frames';frames.mkdir(exist_ok=True)
with (W/(v+'.iso')).open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
 fs=iso_files(m);p,n=fs['/PSP_GAME/USRDIR/START_JP.LZS'];raw=dec(m[p:p+n]);p,n=fs['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=m[p:p+n]
 talk=dict(start(raw))['talk00.dat'];bank=e[0x392800:];count=len(bank)//128
console=open(d/'console.log','w');proc=subprocess.Popen([str(W/'runtime/launch.sh'),v],stdout=console,stderr=subprocess.STDOUT,env=dict(os.environ,LP_NUM_THREADS='1'))
qa={'emulator':'PPSSPP 1.20.4 Linux','boot_log':False,'native_start_byte_exact':False,'bank_rows_observed':{},'bank_errors':[],'captures':[],'new_ids_verified':[]}
def sample():
 maps=Path(f'/proc/{proc.pid}/maps').read_text()
 for l in maps.splitlines():
  mt=re.match(r'([a-f0-9]+)-([a-f0-9]+) rw-s 00204000 .*ppsspp.*ram',l)
  if mt and int(mt[2],16)-int(mt[1],16)==0x2000000:
   a=int(mt[1],16)
   with open(f'/proc/{proc.pid}/mem','rb',buffering=0) as m:return os.pread(m.fileno(),0x2000000,a)
 return None
try:
 for sec in range(130):
  time.sleep(1)
  if proc.poll() is not None:print('exit',proc.returncode,flush=True);break
  try:
   ram=sample()
   if ram:
    if not qa['native_start_byte_exact']:
     p=ram.find(raw[:80])
     if p>=0 and ram[p:p+len(raw)]==raw:qa['native_start_byte_exact']=True;print('START BYTE EXACT',flush=True)
    error=struct.unpack_from('<I',ram,0xd40700)[0]
    if error and (not qa['bank_errors'] or qa['bank_errors'][-1]!=error):qa['bank_errors'].append(error);print('ERROR',error,flush=True)
    for i in range(16):
     a=0xd3ff00+i*128;b=ram[a:a+128];tag=struct.unpack_from('<I',b,124)[0]
     if tag>>16==0xa09a:
      ix=tag&65535
      if ix>=count:raise AssertionError(('tag',ix))
      same=b==bank[ix*128:(ix+1)*128]
      if str(ix) not in qa['bank_rows_observed']:
       qa['bank_rows_observed'][str(ix)]=same;print('BANK',ix,same,flush=True)
       if ix>=10640 and same:qa['new_ids_verified'].append(ix)
  except (OSError,FileNotFoundError):pass
  # Keep input control explicit; use Circle/X keyboard mappings to skip opening and start,
  # select first title option once title is visible. Capture before decisions.
  if sec in (7,12,18,24,30): (frames/'key').write_text('29 180')
  if sec==39:(frames/'key').write_text('82 160') # UP
  if sec in (43,48,53,58): (frames/'key').write_text('27 180') # X, alternate confirm
  if sec in (63,68,73,78,83,88,93,98,103,108,113,118,123): (frames/'key').write_text('29 180')
  if sec in (10,20,30,38,42,47,52,57,62,67,72,77,82,87,92,97,102,107,112,117,122,127):
   (frames/'shot').write_text(f'sec{sec:03}');qa['captures'].append(sec)
  if sec%10==0:print('seconds',sec,'frames',len(list(frames.glob('*.ppm'))),'bank',len(qa['bank_rows_observed']),flush=True)
  if len(qa['new_ids_verified'])>=5 and sec>=70:break
finally:
 if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
 console.close()
 for p in frames.glob('*.ppm'):
  try:Image.open(p).save(p.with_suffix('.png'))
  except:pass
 qa['boot_log']='Booted ' in (d/'console.log').read_text()
 (W/'out/A09AT_RUNTIME_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
 print(qa,flush=True)
