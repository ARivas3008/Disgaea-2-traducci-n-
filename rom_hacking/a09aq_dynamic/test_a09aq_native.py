#!/usr/bin/env python3
"""Run the four actual native dynamic insertion branches under PPSSPP.
A private QA copy redirects only startup and the common continuation; not distributable."""
import sys,struct,subprocess,os,time,re,json,pathlib
from build_a09aq import *
from disk_bank import R as REGS
W=pathlib.Path(__file__).resolve().parent.parent
db=(W/'aq/A09AP_InProgramTxtDB.dat').read_bytes()[8:].split(b'\0\0')
for i in range(723,744):print(i,db[i],flush=True)
def trans(src):
 out=bytearray();i=0
 while i<len(src) and src[i]:
  x=src[i];i+=1
  if x<128:out.extend((0xf0,CODES.get(chr(x),CODES['?'])))
  elif i<len(src) and src[i]:out.extend((x,src[i]));i+=1
  else:break
 return bytes(out)
cases=[(0,db[i],3,b'\xf0'+bytes([CODES['.']])*1, f'DB {i}') for i in range(723,744)]
cases += [(i,b'Lanza',0,b'',f'slot {i}') for i in range(4)]
cases += [(1,b'Bast\xf0Cn',1,b'\xf0'+bytes([CODES['!']]),'mixed accent'),(2,b'\x82\xa0A',2,b'', 'SJIS mixed'),(3,b'12345',0,b'','number'),(0,b'abcde',54,b'\xf0'+bytes([CODES['.']]),'full reserved'),(1,b'A'*100,50,b'\xf0'+bytes([CODES['.']])*1,'limited width'),(0,b'A'*32,0,b'','no NUL within cap'),(3,b'A\xf0',0,b'','incomplete pair')]
# Distinct context per case. Prefix rows are initialized to known glyphs;
# adjacent-row sentinels detect unintended writes.
c=[];start=0x08d41000;mark=0x099f0000
def e(w):c.append(w)
def li(r,v):e(I(15,r,'zero',v>>16));e(I(13,r,r,v&65535))
def store_bytes(addr,data):
 li('t0',addr)
 for i in range(0,len(data),4):
  x=int.from_bytes(data[i:i+4].ljust(4,b'\0'),'little');li('t1',x);e(I(43,'t1','t0',i))
for j,(slot,src,col,suffix,name) in enumerate(cases):
 ctx=0x09000000+j*0x10000;row=j%3;dest=ctx+0x3874+row*112
 li('s2',ctx);li('t0',col);e(I(41,'t0','s2',0x3862));li('t0',row);e(I(41,'t0','s2',0x3864))
 # Put a suffix after dynamic insertion; context pointer is native.
 li('t0',ctx+0xe000);li('t1',ctx+0xd2b0);e(I(43,'t0','t1',0))
 store_bytes(ctx+0xe000,suffix+b'\0')
 store_bytes(ctx+SLOTS[slot],src+b'\0')
 if col:store_bytes(dest,bytes((0xf0,CODES['X']))*col)
 store_bytes(dest+112,b'\x5a\x5a\x5a\x5a')
 e(J(ENTRIES[slot],3));e(0)
li('t0',mark);li('t1',0x41513941);e(I(43,'t1','t0',0));e(J(start+4*len(c)));e(0)
print('harness',len(c)*4,flush=True)
assert len(c)*4<0x4b00
P=W/'AQ_QA_NATIVE.iso';subprocess.run(['cp','--reflink=auto',str(W/'A09AQ.iso'),str(P)],check=True)
with P.open('r+b') as f:
 pos=859052032
 f.seek(pos+0x54);f.write(struct.pack('<II',J(start),0));f.seek(pos+0x18a4d0);f.write(struct.pack('<%dI'%len(c),*c))
 f.seek(pos+END-BASE);f.write(struct.pack('<II',A(8,'zero','ra'),0))
rt=W/'runtime';d=rt/'AQ_QA_NATIVE';(d/'frames').mkdir(parents=True,exist_ok=True)
p=subprocess.Popen([str(rt/'launch.sh'),'AQ_QA_NATIVE'],stdout=open(rt/'AQ_QA_NATIVE.log','w'),stderr=subprocess.STDOUT,env={**os.environ,'LP_NUM_THREADS':'2'})
try:
 for sec in range(25):
  time.sleep(1)
  if p.poll() is not None:raise RuntimeError('PPSSPP exited')
  for line in pathlib.Path(f'/proc/{p.pid}/maps').read_text().splitlines():
   m=re.match(r'([a-f0-9]+)-([a-f0-9]+) rw-s 00204000 .*ppsspp.*ram',line)
   if not m:continue
   a,b=int(m[1],16),int(m[2],16)
   if b-a!=0x2000000:continue
   with open(f'/proc/{p.pid}/mem','rb',buffering=0) as f:mem=os.pread(f.fileno(),b-a,a)
   def read(v,n):return mem[v-0x08000000:v-0x08000000+n]
   if read(mark,4)!=b'A9QA':continue
   checks=[]
   for j,(slot,src,col,suffix,name) in enumerate(cases):
    ctx=0x09000000+j*0x10000;dest=ctx+0x3874+(j%3)*112
    want=trans(src[:CAPS[slot]])[:2*max(0,55-col-len(suffix)//2)]
    prefix=bytes((0xf0,CODES['X']))*col
    actual=read(dest,len(prefix)+len(want)+1)
    count=struct.unpack('<H',read(ctx+0x3862,2))[0]
    assert actual==prefix+want+b'\0' and count==col+len(want)//2 and read(dest+112,4)==b'ZZZZ',(name,actual.hex(),(prefix+want+b'\0').hex(),count,read(dest+112,4))
    checks.append({'case':name,'slot':slot,'input_hex':src.hex(),'glyphs':len(want)//2,'expected_and_actual_match':True,'adjacent_row_unchanged':True})
   report={'ppsspp':'1.20.4','actual_native_routine':True,'count':len(checks),'checks':checks,'success':True}
   (W/'out/A09AQ_NATIVE_QA.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS',len(checks),flush=True);sys.exit(0)
 raise RuntimeError('marker not found')
finally:
 p.terminate();p.wait(timeout=15)
