#!/usr/bin/env python3
"""Boot unmodified A09AO with normal savedata and all 18 A09AN DLC files installed.
No game assets written to report. Log RAM table identities and title/game frames."""
import os,sys,struct,time,re,mmap,subprocess,zipfile,json,hashlib,shutil
from pathlib import Path
ROOT=Path('work').resolve();sys.path.insert(0,str(ROOT));from build_a09ao import *
rt=ROOT/'runtime';d=rt/'A09AO';psp=d/'cfg/ppsspp/PSP';gam=psp/'GAME/ULJS00183';gam.mkdir(parents=True,exist_ok=True);(d/'frames').mkdir(exist_ok=True)
source=ROOT/'runtime/AN_ASSEMBLY/cfg/ppsspp/PSP/SAVEDATA';shutil.copytree(source,psp/'SAVEDATA',dirs_exist_ok=True)
with zipfile.ZipFile(OUTPUT/DLC) as z:z.extractall(gam)
# Expected current versions of TALK00, actual base and all 5 DLC variants.
variants={}
with open(ROOT/'A09AO.iso','rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
 p,n=iso_files(m)['/PSP_GAME/USRDIR/START_JP.LZS'];t=dict(start(dec(m[p:p+n])))['talk00.dat'];variants[sha(t)]=t
for f in sorted(gam.glob('*.EDAT')):
 t=dict(start(dec(dict(nis(f.read_bytes()))['start_jp.lzs'])))['talk00.dat'];variants[sha(t)]=t
old=bytes.fromhex('017f1a202c7300017f1a20703f00017f1a20633100');event=next(b for ev,b in records(t) if ev==2614001);print('EXPECT',len(variants),len(event),flush=True)
p=subprocess.Popen([str(rt/'launch.sh'),'A09AO'],stdout=open(rt/'A09AO.log','w'),stderr=subprocess.STDOUT,env={**os.environ,'LP_NUM_THREADS':'2'})
results=[];last=None
try:
 for sec in range(240):
  time.sleep(1)
  if sec in (5,10,15,20,25,30,35,40,45): (d/'frames/key').write_text('40 300')
  if sec in (65,75,85,95,105,115,125,135,145,155): (d/'frames/key').write_text('27 300')
  if sec in (165,175,185): (d/'frames/key').write_text('29 300')
  if sec%5:continue
  for line in Path(f'/proc/{p.pid}/maps').read_text().splitlines():
   m=re.match(r'([a-f0-9]+)-([a-f0-9]+) rw-s 00204000 .*ppsspp.*ram',line)
   if not m:continue
   a,b=int(m[1],16),int(m[2],16)
   if b-a!=0x2000000:continue
   with open(f'/proc/{p.pid}/mem','rb',buffering=0) as f:ram=os.pread(f.fileno(),b-a,a)
   if not ram:continue
   found=[]
   for h,t0 in variants.items():
    off=ram.find(t0[:80]);
    if off>=0 and ram[off:off+len(t0)]==t0:found.append([h,hex(off+0x08000000)])
   q={'old_token_triplet':ram.count(old),'correct_event_count':ram.count(event),'verified_talk00_tables':found,'bank_errors':struct.unpack_from('<I',ram,0xd40700)[0]}
   if q!=last:print(sec,q,flush=True);results.append({'sec':sec,**q});last=q;(OUTPUT/'A09AO_GAME_QA.json').write_text(json.dumps(results,indent=2)+'\n')
   break
  if sec%15==0:(d/'frames/shot').write_text(f'check{sec}')
finally:
 p.terminate();p.wait(timeout=10)
