"""Execute the generated stand-alone MIPS guard against synthetic buffers.
No game ROM or emulator needed for this control-flow test beyond the user A09T ELF.
"""
import struct,random
from pathlib import Path
from fix_legacy_titles import VA,APPEND,FALLBACK,build_payload,BANK
E=Path('A09T.elf').read_bytes();P,R=build_payload(E);U=struct.Struct('<I');SRC=0x10000;DEST=0x20000;STACK=0x30000;RET=0x40000

def emulate(source):
 mem={VA+i:x for i,x in enumerate(P)};mem.update({SRC+i:x for i,x in enumerate(source)});mem.update({x:0xa5 for x in range(STACK-32,STACK)});rg=[0]*32;rg[4]=DEST;rg[5]=SRC;rg[29]=STACK;rg[31]=RET;pc=VA;pending=None;result=None;seen=[]
 def get(a):
  if a>=SRC and a<SRC+100:seen.append(a-SRC)
  return mem[a]
 def read32(a):return int.from_bytes(bytes(get(a+i) for i in range(4)),'little')
 def wr(a,x):
  for j in range(4):mem[a+j]=(x>>(8*j))&255
 for _ in range(30000):
  if pc in (APPEND,FALLBACK):
   t=rg[5];o=bytearray()
   while mem[t]!=0:o.append(mem[t]);t+=1
   result=(pc,bytes(o))
   if rg[31]==RET:break
   pc=rg[31];continue
  if pc==RET:break
  w=read32(pc);op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;im=w&65535;si=im-(65536 if im&32768 else 0);new=None
  if op==0:
   if w==0:pass
   elif w&63==0x21:rg[rd]=(rg[rs]+rg[rt])&0xffffffff
   elif w&63==8:new=rg[rs]
   else:raise AssertionError(hex(w))
  elif op in (2,3):
   if op==3:rg[31]=pc+8
   new=(pc&0xf0000000)|((w&0x3ffffff)<<2)
  elif op in (4,5):
   take=(rg[rs]==rg[rt]) if op==4 else (rg[rs]!=rg[rt]);new=pc+4+si*4 if take else pc+8
  elif op==9:rg[rt]=(rg[rs]+si)&0xffffffff
  elif op==11:rg[rt]=int(rg[rs]<(si&0xffffffff))
  elif op==13:rg[rt]=rg[rs]|im
  elif op==15:rg[rt]=im<<16
  elif op==36:rg[rt]=get(rg[rs]+si)
  elif op==40:mem[rg[rs]+si]=rg[rt]&255
  elif op==43:wr(rg[rs]+si,rg[rt])
  elif op==35:rg[rt]=read32(rg[rs]+si)
  else:raise AssertionError(hex(w))
  rg[0]=0;pc=pending if pending is not None else pc+4;pending=new
 else:raise AssertionError('no return')
 assert rg[29]==STACK and max(seen,default=0)<=18 and bytes(mem[SRC+i] for i in range(len(source)))==source
 return result
n=0
for i in R['prefix_ids']:
 t=E[BANK+i*112:BANK+(i+1)*112].split(b'\0')[0];assert emulate(t[:19]+b'\x03\x91\xa5\0')==(APPEND,f'~@{i:04d}@~'.encode());n+=1
assert emulate(b'~@1669@~\0'+b'\x03'*12)==(FALLBACK,b'~@1669@~')
assert emulate(b'X'*19+b'\x03\xff\0')==(FALLBACK,b'X'*19)
assert emulate(b'X'*18+b'\xf0\x03\0')==(FALLBACK,b'X'*18)
assert emulate(b'X'*17+b'\xf0A\x03\0')==(FALLBACK,b'X'*17+b'\xf0A')
assert emulate(b'Cart\xf0Bro\0'+b'\x03'*12)==(FALLBACK,b'Cart\xf0Bro')
print('PASS',n,'legacy prefixes; marker, unknown fixed field, orphan lead, complete multibyte, short title; adjacent bytes preserved')
