"""Instruction-level MIPS tests for targeted A09X field guards.
Native graphics and formatter are intercepted at their entry (not visual tests).
"""
from pathlib import Path
import struct,json,random
from fix_names_x import *
E=Path('A09X.elf').read_bytes();P=json.loads(Path('names_report.json').read_text());L={k:int(v,16) for k,v in P['routine_addresses'].items()}
H=[struct.unpack_from('<8I',E,struct.unpack_from('<I',E,28)[0]+i*32) for i in range(struct.unpack_from('<H',E,44)[0])]
SRC=0x10000;DST=0x20000;STACK=0x30000;RET=0x40000;MASK=0xffffffff
def run(entry,source,dest=b'',mode='copy',cap=21,id=0):
 mem={};base=bytearray(b'\xa5'*128);base[:len(dest)]=dest
 for p,b in enumerate(base):mem[DST+p]=b
 for p,b in enumerate(source):mem[SRC+p]=b
 for p in range(STACK-256,STACK+128):mem[p]=0
 for _,p,v,_,n,_,_,_ in H:
  if v>=0x8d49000:
   mem.update({v+i:b for i,b in enumerate(E[p:p+n])})
 r=[0]*32;r[4]=DST;r[5]=SRC;r[29]=STACK;r[31]=RET;r[11]=id;r[10]=id
 if mode=='draw':r[4]=10;r[5]=20;r[6]=123;r[7]=0x1234;r[8]=SRC;r[9]=8;r[10]=0
 if mode=='fmt':r[4]=DST;r[5]=0x50000;r[6]=SRC;r[7]=123;r[8]=456;r[9]=789;r[10]=10;r[11]=11
 if mode=='marker':r[30]=SRC
 seen=[];events=[]
 def read(a):
  if SRC<=a<SRC+128:seen.append(a-SRC)
  assert a in mem,('unmapped read',hex(a),hex(pc))
  return mem[a]
 def u32(a):return sum(read(a+i)<<(i*8) for i in range(4))
 def wr(a,v): 
  for i in range(4):mem[a+i]=(v>>(i*8))&255
 def cstr(a):
  b=bytearray()
  while read(a):b.append(read(a));a+=1
  return bytes(b)
 pc=entry;pending=None
 for _ in range(8000):
  if pc==RET:break
  if pc in (DRAW,FORMAT):
   events.append((pc,cstr(r[8] if pc==DRAW else r[6]),tuple(r[4:12])));pc=r[31];continue
  if pc in (0x8d443a8,0x8d44634,0x89215c0,0x89215e0):
   events.append((pc,cstr(r[30]) if pc==0x8d443a8 else None,tuple(r[4:12])));break
  w=u32(pc);op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;sh=(w>>6)&31;im=w&65535;si=im-(65536 if im&32768 else 0);nxt=None
  if op==0:
   f=w&63
   if w==0:pass
   elif f==33:r[rd]=(r[rs]+r[rt])&MASK
   elif f==0:r[rd]=(r[rt]<<sh)&MASK
   elif f==8:nxt=r[rs]
   else:raise AssertionError(hex(w))
  elif op in (2,3):
   if op==3:r[31]=pc+8
   nxt=(pc&0xf0000000)|((w&0x3ffffff)<<2)
  elif op in (4,5):
   take=(r[rs]==r[rt]) if op==4 else (r[rs]!=r[rt]);nxt=pc+4+si*4 if take else pc+8
  elif op==9:r[rt]=(r[rs]+si)&MASK
  elif op==11:r[rt]=int(r[rs]<(si&MASK))
  elif op==13:r[rt]=r[rs]|im
  elif op==15:r[rt]=im<<16
  elif op==36:r[rt]=read(r[rs]+si)
  elif op==35:r[rt]=u32(r[rs]+si)
  elif op==40:mem[r[rs]+si]=r[rt]&255
  elif op==43:wr(r[rs]+si,r[rt])
  else:raise AssertionError(hex(w))
  r[0]=0;pc=pending if pending is not None else pc+4;pending=nxt
 else:raise AssertionError('timeout')
 assert r[29]==STACK
 assert bytes(mem[SRC+i] for i in range(len(source)))==source
 if mode=='copy':
  got=cstr(DST);assert len(got)<cap;assert bytes(mem[DST+i] for i in range(cap,128))==bytes(base[cap:]);return got,max(seen,default=-1)
 return events,r
def test():
 n=0;D=Path('char.dat').read_bytes();O=Path('CHAR_OUT.dat').read_bytes()
 for d,stride in [(D,246),(O,258)]:
  for i in range((len(d)-8)//stride):
   for j,typ,cap in [(0,'name',21),(23,'title',19)]:
    s=d[8+i*stride+j:8+i*stride+j+23];t=s.split(b'\0')[0]
    got,read=run(L[typ+'_copy'],s,cap=cap)
    assert (got==t or got.startswith(b'~@')) and read<cap,(i,t,got,read)
    n+=1
 print('native char tables',n)
 for name,cap in [('name',21),('title',19)]:
  f=L[name+'_copy']
  for k in range(cap+1):
   for m in (b'X',b'\xf0A',b'\x82\xa0'):
    t=(m*k)[:cap];s=t+b'\x03\x93\xfa\x00'
    got,read=run(f,s,cap=cap);assert read<cap,(name,k,got,read)
    assert b'\x03' not in got and not got.endswith(b'\xf0') and not got.endswith(b'\x82')
    n+=1
  assert run(f,b'\x81H'*3+b'\0',cap=cap)[0]==b'???';n+=1
  for t in [b'Rozy',b'Adell',b'Cart\xf0Bro',b'~@1669@~',b'\x82\xa0']:
   assert run(f,t+b'\0',cap=cap)[0]==t;n+=1
 # Every historical title, including Rozalin and Adell, resolved on all paths.
 for i in range(53):
  p=0x1bd100+0x120+32*i;prefix=E[p:p+19];mark=E[p+20:p+28]
  assert run(L['title_copy'],prefix+b'\x03\x93\xfa\x00',cap=19)[0]==mark;n+=1
  ev,_=run(L['title_draw'],prefix+b'\x03\x93\xfa\x00',mode='draw');assert ev[0][1]==mark;n+=1
 # New 21+ names retain their full names through markers.
 for i in range(2):
  p=OFF+32*i;prefix=E[p:p+20];mark=E[p+20:p+28]
  assert run(L['name_copy'],prefix+b'\x03\x93\xfa\x00',cap=21)[0]==mark;n+=1
  assert run(L['name_draw'],prefix+b'\x03\x93\xfa\x00',mode='draw')[0][0][1]==mark;n+=1
  ev,_=run(L['name_format'],prefix+b'\x03\x93\xfa\x00',mode='fmt');assert ev[0][1]==mark and ev[0][2][3:]==(123,456,789,10,11);n+=1
 for typ,cap in [('name',21),('title',19)]:
  for k in range(cap):
   t=b'X'*k+b'\0';got,_=run(L[typ+'_append'],b'\xf0A'+b'Y'*40+b'\0',t,cap=cap);assert len(got)<cap and not got.endswith(b'\xf0');n+=1
 ev,_=run(L['extra_marker'],b'~@1747@~\0',mode='marker',id=1747);assert ev[0][0]==0x8d443a8
 ev,_=run(L['extra_marker'],b'~@1748@~\0',mode='marker',id=1748);assert ev[0][0]==0x8d44634
 for i in [0,1394,1746,1747,1748,2000]:
  ev,r=run(L['extra_width'],b'~@1747@~\0',mode='width',id=i)
  assert (r[2]==130 if i==1747 else ev[0][0]==(0x89215c0 if i<1747 else 0x89215e0))
 print('PASS',n,'cases plus width/renderer checks')
if __name__=='__main__':test()
