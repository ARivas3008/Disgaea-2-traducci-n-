#!/usr/bin/env python3
from subprocess import Popen
from pathlib import Path
import sys,time,re,os,struct,hashlib,json
root=Path('work/runtime').resolve()
v=sys.argv[1]; d=root/v; (d/'frames').mkdir(parents=True,exist_ok=True)
p=Popen([str(root/'launch.sh'),v],stdout=open(root/(v+'.log'),'w'),stderr=-2)
def sample():
 maps=Path(f'/proc/{p.pid}/maps').read_text()
 for l in maps.splitlines():
  m=re.match(r'([a-f0-9]+)-([a-f0-9]+) rw-s 00204000 .*ppsspp.*ram',l)
  if not m:continue
  a,b=int(m[1],16),int(m[2],16)
  if b-a!=0x2000000:continue
  with open(f'/proc/{p.pid}/mem','rb',buffering=0) as f: return os.pread(f.fileno(),b-a,a)
 return None
expected=Path('work/extracted/A09AL/START_JP/InProgramTxtDB.dat').read_bytes()
sys.path.insert(0,'work')
from build_a09am import label
expected = label(expected) if v.startswith('A09AN') or v=='A09AM' else expected
last=None;start=time.monotonic();seen=0
try:
 for sec in range(180):
  time.sleep(1)
  if sec in (5,10,15,20,25,30,35,40,45,110,120,130,140):
   (d/'frames/key').write_text('40 250')
  if sec % 5:continue
  try:b=sample()
  except Exception as e:print('sample',repr(e),flush=True);continue
  if not b:continue
  off=b.find(b'Panel base: permite desplegar y retirar personajes')-8
  if off>=0:
   x=b[off:off+len(expected)];n=sum(a!=c for a,c in zip(x,expected));cnt=struct.unpack_from('<I',b,0xd262cc)[0]
   ptrs=[]
   for i in (916,917,918):
    t=struct.unpack_from('<I',b,0xd262d0+4*i)[0]-0x8000000
    ptrs.append(b[t:t+96].split(b'\0')[0].decode('latin1') if 0<=t<len(b) else None)
   q={'elapsed_s':sec,'db_offset':hex(off),'expected_db_sha256':hashlib.sha256(expected).hexdigest(),'runtime_db_sha256':hashlib.sha256(x).hexdigest(),'db_mismatched_bytes':n,'runtime_count':cnt,'title_strings':ptrs}
   if q['db_mismatched_bytes']!=last or cnt or sec%15==0:
    print(v,q,flush=True);last=n
    (d/'title_qa.json').write_text(json.dumps(q,indent=2));(d/'ram.bin').write_bytes(b)
   if cnt==1105 and all(ptrs):
    (d/'frames/shot').write_text('title_verified')
    seen+=1
    if seen>=3:break
  if sec%15==0:(d/'frames/shot').write_text(f'check{sec}')
finally:
 p.terminate();p.wait(timeout=10)
