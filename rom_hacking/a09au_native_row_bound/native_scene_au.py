"""Private PPSSPP diagnostic: exact scene row tokens through actual engine bank parser+glyph writer.
Exit sites are replaced only on diagnostic copies, so we can call native char steps at boot.
No game strings or ISO are published. Verifies C-string termination, not visual scene progression."""
import mmap,struct,os,subprocess,time,re,json,hashlib
from pathlib import Path
from native_b import nis
from iso9660 import iso_files
from profile import records,groups,rid,inline
from verify_a09au import row
from reflow import WIDTH
from guard_au import jump
W=Path(__file__).resolve().parent
BASE=0x08d41000;CTX=0x09c00000;TOK=BASE+0x500
SENT=CTX+0x80;BUF=CTX+0x3874
def w(*i):return struct.pack('<%dI'%len(i),*i)
def read(p):
 f=p.open('rb');m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);ix=iso_files(m)
 ep,el=ix['/PSP_GAME/SYSDIR/EBOOT.BIN'];s,z=ix['/PSP_GAME/USRDIR/SCRIPTPACK.DAT'];b=dict(nis(m[s:s+z]))['talk07_jp.dat'];e=m[ep:ep+el];m.close();f.close()
 return ep,e,list(groups(records(b)[922][1]))
def ids(g):return [rid(m[0][3:6]) for m in g if m[0][1:3]==b'\x7f\x1a']
p0=W/'A09AT.iso';p1=W/'A09AU.iso';ep,e0,gs=read(p0);_,e1,gt=read(p1)
ix=next(i for i,g in enumerate(gs) if ids(g)==[13862,13863,13864])
g0,g1=gs[ix],gt[ix];assert len(g0)==len(g1)==3
def payload(g,e):return [inline(row(m,e)[0]) for m in g]
old=payload(g0,e0);new=payload(g1,e1);assert [len(b) for b in old]==[112,112,32] and all(len(b)+1<=101 for b in new)
def fixture(p,tag,g,rows,guarded):
 ep,e,_=read(p);q=W/(tag+'.iso')
 subprocess.run(['cp','--reflink=auto',str(p),str(q)],check=True)
 c=[];emit=c.append
 def li(r,v):emit(0x3c000000|r<<16|(v>>16));emit(0x34000000|r<<21|r<<16|(v&65535))
 def sw(rt,rs,off):emit(0xac000000|rs<<21|rt<<16|(off&65535))
 def sh(rt,rs,off):emit(0xa4000000|rs<<21|rt<<16|(off&65535))
 def addiu(rt,rs,v):emit(0x24000000|rs<<21|rt<<16|(v&65535))
 def call(a):emit(0x0c000000|((a>>2)&0x3ffffff));emit(0)
 li(18,CTX);li(8,BUF);li(9,4*112//4)
 # clear row area for deterministic comparison
 z=len(c);sw(0,8,0);addiu(8,8,4);addiu(9,9,-1);emit(0x1520fffc);emit(0)
 for x in (0x3862,0x3864,0x3866,0x3860,0x386c):sh(0,18,x)
 for i,(m,b) in enumerate(zip(g,rows)):
  li(8,CTX+0x10000);li(9,TOK+i*16+1);sw(9,8,-11600)
  li(22,len(b)//2+1)
  t=len(c);call(0x08891774);addiu(22,22,-1);emit(0x16c00000|((t-(len(c)+1))&65535));emit(0)
 li(8,SENT);li(9,0x41553031);sw(9,8,0);emit(jump(BASE+4*len(c)));emit(0)
 code=w(*c);assert len(code)<TOK-BASE
 with q.open('r+b') as f:
  f.seek(ep+0x54);f.write(w(jump(BASE),0))
  f.seek(ep+0x18a4d0);f.write(code);f.seek(ep+0x18a4d0+(TOK-BASE));f.write(b''.join(bytes(m[0]).ljust(16,b'\0') for m in g))
  for addr,expect in [(0x088917ec,0x1000047b),(0x08891b40,0x2610ffff)]:
   f.seek(ep+addr-0x08804000+0x54);assert f.read(4)==w(expect);f.seek(-4,1);f.write(w(0x03e00008,0))
 return q
def expected(rows,guarded):
 a=bytearray(448)
 for i,b in enumerate(rows):
  if guarded:b=b[:110]
  a[112*i:112*i+len(b)+1]=b+b'\0'
 return bytes(a)
jobs={}
for tag,p,g,rs,guarded in [('NATIVE_AT_BAD',p0,g0,old,False),('NATIVE_AU_FIXED',p1,g1,new,True),('NATIVE_AU_GUARD',p1,g0,old,True)]:
 q=fixture(p,tag,g,rs,guarded);d=W/'runtime'/tag;d.mkdir(exist_ok=True);proc=subprocess.Popen([str(W/'runtime/launch.sh'),tag],stdout=open(d/'console.log','w'),stderr=subprocess.STDOUT,env=dict(os.environ,LP_NUM_THREADS='1'));jobs[tag]=(proc,rs,guarded,q)
qa={}
try:
 for sec in range(40):
  time.sleep(1)
  for tag,(proc,rs,guarded,q) in jobs.items():
   if tag in qa:continue
   if proc.poll() is not None:raise RuntimeError((tag,proc.returncode))
   maps=Path(f'/proc/{proc.pid}/maps').read_text()
   for l in maps.splitlines():
    m=re.match(r'([a-f0-9]+)-([a-f0-9]+) rw-s 00204000 .*ppsspp.*ram',l)
    if not m or int(m[2],16)-int(m[1],16)!=0x2000000:continue
    a=int(m[1],16)
    with open(f'/proc/{proc.pid}/mem','rb',buffering=0) as f:
     def get(va,n):return os.pread(f.fileno(),n,a+va-0x08000000)
     if get(SENT,4)!=w(0x41553031):continue
     buf=get(BUF,448);exp=expected(rs,guarded);counts=get(CTX+0x3862,6)
     assert buf==exp,(tag,buf.hex(),exp.hex(),counts.hex())
     assert struct.unpack('<H',counts[2:4])[0]==3
     lengths=[buf[i*112:].index(0) for i in range(3)]
     assert (lengths==[256,144,32]) if tag=='NATIVE_AT_BAD' else all(n<=110 for n in lengths)
     qa[tag]={'scene_event':702,'table':'talk07_jp.dat','record_index':922,'input_native_bytes':[len(b) for b in rs],'actual_c_string_lengths':lengths,'row_extent':112,'byte_exact':True,'glyph_bound':guarded,'bank_errors':struct.unpack('<I',get(0x08d40700,4))[0]}
     assert qa[tag]['bank_errors']==0
     print(tag,qa[tag],flush=True);proc.terminate();break
  if len(qa)==len(jobs):break
 assert len(qa)==len(jobs),qa
 (W/'out/A09AU_NATIVE_SCENE_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
finally:
 for proc,rs,guarded,q in jobs.values():
  if proc.poll() is None:proc.terminate()
  proc.wait(timeout=15);q.unlink(missing_ok=True)
