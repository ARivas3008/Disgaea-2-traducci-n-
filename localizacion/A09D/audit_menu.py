#!/usr/bin/env python3
"""Conservative MIPS static candidate finder. Only constants and direct DB call sites; manual validation required."""
from pathlib import Path
import struct,json,sys,mmap
BIAS=0x8803fac;EB=859052032;EL=3745216
P=Path(__file__).resolve().parent
from native_b import start,dec
def s16(x):return x if x<32768 else x-65536
def main(path):
 with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  e=m[EB:EB+EL];sz=struct.unpack_from('<I',m,52920)[0];db=dict(start(dec(m[511639552:511639552+sz])))['InProgramTxtDB.dat']
 bank=0x18f000;table=e[0x8912350-BIAS:0x8912350-BIAS+160]
 data=[b for b in db[8:].split(b'\0') if b];assert len(data)==1105
 def text(i):
  b=data[i]
  if b.startswith(b'~@') and b.endswith(b'@~'):
   n=int(b[2:-2]);b=e[bank+n*112:bank+(n+1)*112].split(b'\0')[0]
  return b
 def wid(x):
  w=i=0
  while i<len(x):
   c=x[i];i+=1
   if c==240:
    if i==len(x):break
    c=x[i]+64;i+=1
   elif c>=128:i+=1;w+=15;continue
   w+=(table[c//2]>>(4*(c%2)))&15
  return w
 def readable(b):
  mapc='áéíóúüÁÉÍÓÚÜñÑ¿¡'
  r='';i=0
  while i<len(b):
   c=b[i];i+=1
   if c==240 and i<len(b):
    n=b[i];i+=1;r+=mapc[n-64] if 64<=n<64+len(mapc) else f'[{n:02X}]'
   elif 32<=c<127:r+=chr(c)
   else:r+=f'[{c:02X}]'
  return r
 v=struct.unpack_from('<%dI'%((0x17d000-0x54)//4),e,0x54)
 base=BIAS+0x54
 calls=[];regs={0:0};stack={};lastdb=None;lastframe=None;window=[]
 def emulate(w,pc):
  op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;imm=w&65535;fn=w&63
  if op in (8,9):regs[rt]=regs.get(rs)+s16(imm) if regs.get(rs) is not None else None
  elif op==13:regs[rt]=(regs.get(rs)|imm) if regs.get(rs) is not None else None
  elif op==15:regs[rt]=imm<<16
  elif op==0:
   if fn in (33,37):regs[rd]=regs[rs]+regs[rt] if fn==33 and regs.get(rs) is not None and regs.get(rt) is not None else (regs[rs]|regs[rt] if fn==37 and regs.get(rs) is not None and regs.get(rt) is not None else None)
   elif fn==0:regs[rd]=regs.get(rt)<<((w>>6)&31) if regs.get(rt) is not None else None
   elif fn not in (8,9,12,13,16,17,18,19,24,25,26,27) and rd:regs[rd]=None
  elif op in (32,33,35,36,37):regs[rt]=None
  elif op==43 and rs==29:stack[imm]=regs.get(rt)
  elif op in (10,11,12,14):regs[rt]=None
  regs[0]=0
 idx=0
 while idx<len(v)-1:
  pc=base+4*idx;w=v[idx];op=w>>26
  if op==3:
   target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2);emulate(v[idx+1],pc+4)
   rr=dict(regs)
   if target==0x8912158:
    i=rr.get(4)
    lastdb=(pc,i) if i is not None and 0<=i<len(data) else None
   elif target in (0x88a734c,0x88a7bec):
    x,y,w,h=[rr.get(j) for j in (4,5,7,8)]
    if all(isinstance(k,int) for k in [x,y,w,h]) and 0<=x<480 and 0<=y<272 and 5<=w<=480 and 5<=h<=272:
     lastframe={'pc':hex(pc),'x':x,'y':y,'w':w,'h':h,'fn':hex(target)};window.append(lastframe)
   elif target in (0x88a84e0,0x8912438):
    x,y=rr.get(4),rr.get(5)
    if lastdb and pc-lastdb[0]<128 and x is not None and y is not None and 0<=x<480 and 0<=y<272:
     i=lastdb[1];bb=text(i);width=wid(bb)
     fs=[f for f in window if pc-int(f['pc'],16)<=0x800 and f['x']<=x<f['x']+f['w'] and f['y']<=y<f['y']+f['h']]
     rec={'pc':hex(pc),'db':i,'label':readable(bb),'width_upper':width,'x':x,'y':y,'render':hex(target),'frames':fs[-2:]}
     if target==0x8912438:rec['pair_width']=rr.get(7)
     calls.append(rec)
   regs={k:v for k,v in regs.items() if 16<=k<=23 or k in (0,28,29,30)}
   idx+=2;continue
  if op==0 and (w&63)==8:
   regs={0:0};lastdb=None;window=[]
  if op in (1,4,5,6,7,20,21,22,23,2):
   # reset volatile registers; retain constants in callee saves, then follow delay slot.
   regs={k:v for k,v in regs.items() if 16<=k<=23 or k in (0,28,29,30)}
  emulate(w,pc);idx+=1
 hits=[]
 for r in calls:
  if r['frames']:
   f=r['frames'][-1];available=f['x']+f['w']-r['x']-3
   if r['width_upper']>available:hits.append({**r,'available':available,'overflow_upper':r['width_upper']-available})
  elif r['x']+r['width_upper']>480:hits.append({**r,'available':480-r['x'],'overflow_upper':r['width_upper']-(480-r['x'])})
 (P/'menu_audit.json').write_text(json.dumps({'count':len(calls),'candidates':hits,'calls':calls},ensure_ascii=False,indent=2))
 for r in sorted(hits,key=lambda x:x['overflow_upper'],reverse=True):print(r['pc'],'id',r['db'],r['width_upper'],'avail',r['available'],r['label'],r['frames'][-1] if r['frames'] else '')
 print('calls',len(calls),'candidates',len(hits))
if __name__=='__main__':main(sys.argv[1])
