"""Run actual MIPS instructions from A09U and A09V for all marker IDs."""
from pathlib import Path
import struct,json
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_V0,UC_MIPS_REG_RA,UC_MIPS_REG_PC
from fix_banner_widths import build,CAP,N
e=Path('A09U.elf').read_bytes();new,table,rep,ws=build(e)
START=0x8921530;END=0x8912280;RET=0x8801000;BUF=0x8802000
def cpu(b):
 u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
 u.mem_map(0x8800000,0x600000)
 ph=struct.unpack_from('<I',b,28)[0];num=struct.unpack_from('<H',b,44)[0]
 for i in range(num):
  t,o,v,_,n,m,*_=struct.unpack_from('<8I',b,ph+32*i)
  if t==1:u.mem_write(v,b[o:o+n])
 result=[]
 def hook(u,a,size,x):
  if a==END:result.append('fallback');u.emu_stop()
  elif a==RET:result.append(u.reg_read(UC_MIPS_REG_V0));u.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook)
 def run(t):
  result.clear();u.mem_write(BUF,t+b'\0'+bytes(32));u.reg_write(UC_MIPS_REG_A0,BUF);u.reg_write(UC_MIPS_REG_RA,RET);u.emu_start(START,RET+4,count=5000);assert len(result)==1,(t,result,hex(u.reg_read(UC_MIPS_REG_PC)));return result[0]
 return run
a=cpu(e);b=cpu(new)
for i,w in enumerate(ws):
 t=f'~@{i:04d}@~'.encode();actual=b(t);assert actual==(w if w<=CAP else 'fallback'),(i,w,actual)
for t in (b'Hello',b'~@x090@~',b'~@1090@~ extra',b'~@1683@~',b'~@9999@~',b'',b'~',b'~@',b'~@1090@@'):
 assert a(t)==b(t)=='fallback',(t,a(t),b(t))
print('PASS',N,'marker IDs, 9 negative cases, old 1091',a(b'~@1091@~'),'new',b(b'~@1091@~'))
