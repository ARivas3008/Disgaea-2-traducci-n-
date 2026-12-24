"""Replay A09Z fullwidth render guard without executing the game."""
from pathlib import Path
import struct,sys,json
BASE=0x08d4aec0
OFF=0x1bf240
PTR=0x08c55bc8
NAME=0x1000
FONT=0x2000
def replay(e,cp,active_header):
 regs=[0]*32;regs[18]=cp[0];regs[30]=NAME
 mem={NAME:cp[0],NAME+1:cp[1]}
 def put(addr,value,n):
  for i in range(n):mem[addr+i]=(value>>(i*8))&255
 def read(addr,n):
  return sum(mem.get(addr+i,0)<<(i*8) for i in range(n))
 put(PTR, FONT if active_header is not None else 0,4)
 if active_header is not None:put(FONT+2,active_header,2)
 def fetch(pc):return struct.unpack_from('<I',e,OFF+pc-BASE)[0]
 def exec_op(w):
  if not w:return
  o=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;i=w&65535;si=i-65536 if i&0x8000 else i
  if o==9:regs[rt]=(regs[rs]+si)&0xffffffff
  elif o==11:regs[rt]=int(regs[rs]<(si&0xffffffff))
  elif o==15:regs[rt]=i<<16
  elif o==13:regs[rt]=regs[rs]|i
  elif o in (35,36,37):regs[rt]=read(regs[rs]+si,{35:4,36:1,37:2}[o])
  else:raise AssertionError(hex(w))
  regs[0]=0
 pc=BASE
 for _ in range(80):
  w=fetch(pc);o=w>>26
  if o in (4,5):
   rs=(w>>21)&31;rt=(w>>16)&31;d=w&65535;d=d-65536 if d&0x8000 else d;take=(regs[rs]==regs[rt])==(o==4)
   exec_op(fetch(pc+4));pc=pc+4+4*d if take else pc+8
  elif o==2:
   exec_op(fetch(pc+4));return {'code':regs[18],'bytes_consumed':regs[30]-NAME,'destination':hex(((pc+4)&0xf0000000)|((w&0x3ffffff)<<2))}
  else:exec_op(w);pc+=4
 raise RuntimeError('no exit')
if __name__=='__main__':
 for file in sys.argv[1:]:
  e=Path(file).read_bytes()
  for header in (0x0c00,None,0x0b00):
   mappings={}
   for c in 'WAza':
    cp=chr(ord(c)+0xfee0).encode('cp932');mappings[c]=replay(e,cp,header)
   print(Path(file).stem, 'header',hex(header) if header is not None else 'NULL',json.dumps(mappings))
  for header in (0x0c00,None,0x0b00):
   rows=[(c,replay(e,chr(ord(c)+0xfee0).encode('cp932'),header)) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz']
   compact=sum(x['code']==ord(c) and x['bytes_consumed']==2 for c,x in rows)
   print('52 fullwidth Latin letters:',header,'compact',compact)
