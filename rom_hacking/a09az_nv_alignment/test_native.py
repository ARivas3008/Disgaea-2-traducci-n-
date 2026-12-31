#!/usr/bin/env python3
"""Run the actual A09AZ MIPS routines in PPSSPP. Intercept only glyph/quad submission,
not coordinate arithmetic. Private diagnostic ISO is deleted; report contains numeric geometry."""
import os,sys,struct,mmap,json,subprocess,time,re,pathlib
W=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(W/'a09ay'));sys.path.insert(0,str(W))
from build_a09ay import *
import zstandard
P=W/'a09az'; base=0x08d41000; glyph_stub=base+0x1300; quad_stub=base+0x1400
D=0x09c00000;LOG=D+0x20;STR=base+0x1700; pal=0x08973fa4
report=json.loads((P/'A09AZ_STATIC_QA.json').read_text()); party=int(report['party_wrapper'],16); narrow=int(report['narrow_wrapper'],16)
# Copy only the private observed font metric table from the user-provided state.
# No table is stored in the report or committed to GitHub.
state=W.parent/'upload/ULJS00183_1.02_0.ppst'
ram=zstandard.ZstdDecompressor().decompress(state.read_bytes()[176:])
def ramread(va,n):return ram[va-0x08000000+0x60:va-0x08000000+0x60+n]
ptr=struct.unpack('<I',ramread(0x08c55bc8,4))[0]
assert 0x08000000<ptr<0x0a000000
metrics=ramread(ptr,0x6000)
FONT=0x09c10000
cases=[]
for y,vals in [(34,[1,9,19,103,5040,9999]),(51,[0,1,19,99,100,999,1000,65535]),(68,[0,42,99,100,999,1000,65535])]:
 for val in vals:cases.append(('panel',y,val,0))
profiles={'party':(175,191,party),'shared_second':(339,355,party),'senator_level':(277,291,narrow),'senator_participations':(277,291,narrow),'senator_defeated':(277,291,narrow),'four_row_selector':(156,170,narrow)}
for kind,(left,right,fn) in profiles.items():
 for val in [0,1,19,40,103,940,1165,9999]+([65535] if kind in ('senator_participations','senator_defeated') else []):
  cases.append((kind,0,val,0))
def li(reg,n):
 return [i(15,0,reg,n>>16),i(13,reg,reg,n&65535)]
def sw(rt,rs,n):return i(43,rs,rt,n)
def lhu(rt,rs,n):return i(37,rs,rt,n)
def jr():return 0x03e00008
cmd=[];emit=cmd.extend
emit(li(16,D));emit(li(8,LOG));emit([sw(8,16,0)])
labels={34:b'Nivel',51:b'Participaciones',68:b'Enem. derrot.'}
label_ptr={}
payload=b''
for y,b in labels.items():
 label_ptr[y]=STR+len(payload);payload+=b+b'\0'
emit(li(8,0x08c55bc8));emit(li(9,FONT));emit([sw(9,8,0)])
for idx,(kind,y,val,caller) in enumerate(cases,1):
 emit(li(8,idx));emit([sw(8,16,4)])
 if kind=='panel':
  ptr=STR+len(payload);payload+=str(val).encode()+b'\0'
  emit([add(4,0,328),add(5,0,y),i(13,0,6,51111),add(7,0,140)])
  emit(li(8,pal));emit(li(9,label_ptr[y]));emit(li(10,ptr))
  emit([jal(NEW),0])
 else:
  left,right,fn=profiles[kind]
  emit([add(4,0,left),add(5,0,29),i(13,0,6,51111)])
  emit(li(7,pal));emit(li(8,val));emit([mv(9,0),jal(fn),0])
emit(li(8,0x41593031));emit([sw(8,16,8),j(base+4*len(cmd)+4),0])
code=w(*cmd);assert len(code)<glyph_stub-base
# Log record: case, kind=1/2, glyph u/code, x1, x2, y.
# For large Font A path, a0 points at actual glyph code & geometry
def stub(kind):
 a=[]
 a+=li(26,D);a += [lw(27,26,0),lw(2,26,4),sw(2,27,0),add(2,0,kind),sw(2,27,4)]
 if kind==1:
  a += [lhu(2,4,0),sw(2,27,8),lw(2,4,4),sw(2,27,12),lhu(3,4,20),addu(2,2,3),sw(2,27,16),lw(2,4,8),sw(2,27,20)]
 else:
  a += [lhu(2,5,28),sw(2,27,8),lhu(2,5,32),sw(2,27,12),lhu(2,5,42),sw(2,27,16),lhu(2,5,34),sw(2,27,20)]
 a += [add(27,27,24),sw(27,26,0),jr(),0]
 return w(*a)
e=(W/'EBOOT_AZ.BIN').read_bytes(); ep,el=0,0
q=W/'NATIVE_AZ_METRICS.iso';shutil.copyfile(W/'A09AZ.iso',q)
with q.open('r+b') as f,mmap.mmap(f.fileno(),0) as m:
 ep,el=iso_files(m)['/PSP_GAME/SYSDIR/EBOOT.BIN']
 def patch(addr,x):p=ep+offset(e,addr);m[p:p+len(x)]=x
 # Private fixture only: append PT_LOAD for font metrics in unreferenced file-offset
 # region, relocating the program table to padding. Retail deliverable untouched.
 ph=struct.unpack_from('<I',e,28)[0];n=struct.unpack_from('<H',e,44)[0]
 tab=e[ph:ph+n*32]+w(1,0x200000,FONT,0,len(metrics),len(metrics),4,16)
 assert not any(e[0x1bf800:0x1bf800+len(tab)])
 assert all(not(o<=0x200000<o+fs) for _,(t,o,v,p,fs,ms,f,al) in elf_segments(e))
 m[ep+0x1bf800:ep+0x1bf800+len(tab)]=tab
 m[ep+0x200000:ep+0x200000+len(metrics)]=metrics
 struct.pack_into('<I',m,ep+28,0x1bf800);struct.pack_into('<H',m,ep+44,n+1)
 patch(0x08804000,w(j(base),0));patch(base,code);patch(glyph_stub,stub(1));patch(quad_stub,stub(2))
 patch(STR-4,b'\0'*4+payload)
 patch(0x088a7ed8,w(j(glyph_stub),0))
 patch(0x088332c0,w(j(quad_stub),0))
 # Native numeric routine's sprite draw call uses 088332c0.
 m.flush()
tag='NATIVE_AZ_METRICS';d=W/'runtime'/tag;d.mkdir(exist_ok=True)
proc=subprocess.Popen([str(W/'runtime/launch.sh'),tag],stdout=open(d/'console.log','w'),stderr=subprocess.STDOUT,env=dict(os.environ,LP_NUM_THREADS='1'))
try:
 for sec in range(35):
  time.sleep(1)
  if proc.poll() is not None:raise RuntimeError(('exit',proc.returncode))
  for l in pathlib.Path(f'/proc/{proc.pid}/maps').read_text().splitlines():
   m=re.match(r'([a-f0-9]+)-([a-f0-9]+) rw-s 00204000 .*ppsspp.*ram',l)
   if not m or int(m[2],16)-int(m[1],16)!=0x2000000:continue
   a=int(m[1],16)
   with open(f'/proc/{proc.pid}/mem','rb',buffering=0) as f:
    def get(va,n):return os.pread(f.fileno(),n,a+va-0x08000000)
    if get(D+8,4)!=w(0x41593031):continue
    end=struct.unpack('<I',get(D,4))[0]
    raw=get(LOG,end-LOG);records=list(struct.iter_unpack('<6I',raw));result=[]
    for idx,(kind,y,val,caller) in enumerate(cases,1):
     sub=[(typ,g,x1,x2,yy) for ix,typ,g,x1,x2,yy in records if ix==idx]
     label=[]
     if kind=='panel':
      label=sub[:len(labels[y])-labels[y].count(b' ')];sub=sub[len(label):]
     assert len(sub)==len(str(val)),(idx,kind,val,sub,label)
     xs=sorted((x1,x2) for typ,g,x1,x2,yy in sub)
     digit_text=''.join(str(((g>>8)-0x4f) if typ==1 else ((g-40)//8)) for typ,g,x1,x2,yy in sorted(sub,key=lambda x:x[2]))
     assert digit_text==str(val),(idx,sub,digit_text)
     if kind=='panel':
      compact=(y==51 and val>=100) or (y==68 and val>=1000)
      assert all(typ==(2 if compact else 1) for typ,*_ in sub),(idx,sub)
      assert max(x2 for x1,x2 in xs)<=468,(idx,sub)
      if compact:assert min(x1 for x1,x2 in xs)>=428,(idx,sub)
      assert max(x2 for typ,g,x1,x2,yy in label)<=min(x1 for x1,x2 in xs),(idx,sub,label)
     else:
      left,right,fn=profiles[kind]
      assert xs[-1]==(right-8,right) and xs[0][0]==right-8*len(str(val)),(idx,sub)
     result.append({'case':kind,'y':y,'value':val,'bounds':xs,'native_type':sub[0][0],'label_right':max((x2 for typ,g,x1,x2,yy in label),default=None)})
    (P/'A09AZ_NATIVE_QA.json').write_text(json.dumps({'actual_emulator':'PPSSPP 1.20.4','method':'native MIPS with actual user-state font metrics and label strings, glyph/quad submission sinks (no visual scene)','passed':True,'cases':result},indent=2)+'\n')
    print('PASS',len(result),len(records),'glyphs',flush=True);print(result,flush=True);sys.exit(0)
  if sec%5==0:print('waiting',sec,flush=True)
 raise RuntimeError('test did not finish')
finally:
 if proc.poll() is None:proc.terminate()
 proc.wait(timeout=15);q.unlink(missing_ok=True)
