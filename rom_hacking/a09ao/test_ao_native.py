#!/usr/bin/env python3
"""Execute actual patched PSP bank-reader in isolated PPSSPP diagnostic ISO.
Only the QA copy changes entry point and trampoline. Never distribute QA ISO."""
import sys,struct,os,re,shutil,time,json,subprocess,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));from build_a09ao import *
P=ROOT/'AO_QA_NATIVE.iso';pos=859052032
ids=[1223,7631,6382,0,10639,1224];startva=0x08d41000;result=0x08d41900
c=[]
def e(w):c.append(w)
def li(r,v):e(I(15,r,'zero',v>>16));e(I(13,r,r,v&65535))
for j,idx in enumerate(ids):
 li('t1',0x08d3fbe0+12*j);li('t4',idx);li('s2',0x09800000+4*j);li('a1',0x09000000);e(J(BASE,3));e(0)
 li('t0',result);e(I(43,'t4','t0',j*8));e(I(43,'t5','t0',j*8+4))
li('t0',result);li('t1',0x414f5445);e(I(43,'t1','t0',0x80));e(J(startva+4*len(c)));e(0)
subprocess.run(['cp','--reflink=auto',str(ROOT/'A09AO.iso'),str(P)],check=True)
with P.open('r+b') as f:
 f.seek(pos+0x54);f.write(struct.pack('<II',J(startva),0));f.seek(pos+0x18a4d0);f.write(struct.pack('<%dI'%len(c),*c));f.seek(pos+0x189c44);f.write(struct.pack('<II',A(8,'zero','ra'),0));
 # Inject wrong but valid row in the last case. Tag identifies its true identity.
 f.seek(pos+BANK+1225*128);bad=f.read(128);f.seek(pos+BANK+1224*128);f.write(bad)
rt=ROOT/'runtime';d=rt/'AO_QA_NATIVE';(d/'frames').mkdir(parents=True,exist_ok=True)
p=subprocess.Popen([str(rt/'launch.sh'),'AO_QA_NATIVE'],stdout=open(rt/'AO_QA_NATIVE.log','w'),stderr=subprocess.STDOUT,env={**os.environ,'LP_NUM_THREADS':'2'})
try:
 for sec in range(25):
  time.sleep(1)
  if p.poll() is not None:raise RuntimeError('PPSSPP exited')
  maps=Path(f'/proc/{p.pid}/maps').read_text()
  for line in maps.splitlines():
   m=re.match(r'([a-f0-9]+)-([a-f0-9]+) rw-s 00204000 .*ppsspp.*ram',line)
   if not m:continue
   a,b=int(m[1],16),int(m[2],16)
   if b-a!=0x2000000:continue
   with open(f'/proc/{p.pid}/mem','rb',buffering=0) as f:
    mem=os.pread(f.fileno(),b-a,a)
    def read(va,n):return mem[va-0x08000000:va-0x08000000+n]
    if read(result+0x80,4)!=b'ETOA':continue
    data=read(result,8*len(ids));checks=[]
    with (ROOT/'A09AO.iso').open('rb') as iso:
     for j,idx in enumerate(ids):
      x,y=struct.unpack_from('<II',data,8*j);row=read(x,y-x+1);iso.seek(pos+BANK+idx*128+3);want=iso.read(125).split(b'\0')[0]+b'\0';assert row==(want if j<len(ids)-1 else b'?\0'),(idx,x,y,row,want);checks.append({'id':idx,'bytes':len(row),'match':True,'fault_injection':j==len(ids)-1})
    errors=struct.unpack('<I',read(0x08d40700,4))[0];assert errors==1,errors
    q={'ppsspp':'1.20.4','native_reader_cases':checks,'errors_after_injected_wrong_row':errors,'success':True};print(json.dumps(q),flush=True);(ROOT/'out/A09AO_NATIVE_QA.json').write_text(json.dumps(q,indent=2)+'\n');sys.exit(0)
 raise RuntimeError('QA magic not found')
finally:
 p.terminate();p.wait(timeout=15)
