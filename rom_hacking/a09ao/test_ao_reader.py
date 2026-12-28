#!/usr/bin/env python3
"""Independent instruction-level validation of the emitted MIPS routine.
PSP I/O syscalls are simulated with exact bytes and injected faults; not a full game test.
"""
import struct,json,time
from build_a09ao import *
E=Path(ROOT/'AN.elf').read_bytes();elf,_=patch_elf(E);code=elf[OFF:OFF+0x224];words=struct.unpack('<%dI'%(len(code)//4),code);MASK=0xffffffff

def run(id,scenario='ok'):
 r=[0]*32;m={};hi=0x12345678;lo=0x87654321;pc=BASE;r[29]=0x09fff000;r[9]=0x08d3fbe0;r[12]=id;r[13]=0x88888888;r[18]=0x09c00000;r[5]=0x09a00001;orig=r[:];fd=17;offset=-1;attempt=0;reads=0;closes=0
 def get(a,n):return sum(m.get(a+i,0)<<(8*i) for i in range(n))
 def put(a,v,n):
  for i in range(n):m[a+i]=(v>>(8*i))&255
 def ex(w,pc):
  nonlocal hi,lo,offset,attempt,reads,closes
  op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;fn=w&63;imm=w&65535;s=imm if imm<32768 else imm-65536;target=None
  if op==0:
   if fn==0:r[rd]=r[rt]<<((w>>6)&31)
   elif fn==33:r[rd]=r[rs]+r[rt]
   elif fn==35:r[rd]=r[rs]-r[rt]
   elif fn==37:r[rd]=r[rs]|r[rt]
   elif fn==27:lo,hi=divmod(r[rs],r[rt])
   elif fn==16:r[rd]=hi
   elif fn==18:r[rd]=lo
   elif fn==17:hi=r[rs]
   elif fn==19:lo=r[rs]
   else:raise AssertionError(('funct',fn,hex(pc)))
  elif op==9:r[rt]=r[rs]+s
  elif op==15:r[rt]=imm<<16
  elif op==13:r[rt]=r[rs]|imm
  elif op in (35,36,37):r[rt]=get(r[rs]+s,{35:4,36:1,37:2}[op])
  elif op in (43,40):put(r[rs]+s,r[rt],4 if op==43 else 1)
  elif op in (4,5,1):
   cond=(r[rs]==r[rt]) if op==4 else ((r[rs]!=r[rt]) if op==5 else r[rs]>=0x80000000)
   target=pc+4+s*4 if cond else pc+8
  elif op in (2,3):
   target=(pc&0xf0000000)|((w&0x3ffffff)<<2)
   if op==3:r[31]=pc+8
  else:raise AssertionError(('op',op,hex(pc)))
  r[0]=0
  for i in (rt,rd,31):r[i]&=MASK
  return target
 def syscall(x):
  nonlocal offset,attempt,reads,closes
  if x==0x08964af0:
   attempt+=1;r[2]=MASK if scenario=='open_fail' else fd;assert r[4]==0x08d3fed4 and r[5]==1
  elif x==0x08964af8:
   assert r[4]==fd and r[5]==0 and r[7]==0 and r[8]==0;offset=r[6];assert offset==BANK+id*128
   r[2]=offset+128 if scenario=='seek_wrong' or (scenario=='seek_once' and attempt==1) else offset;r[3]=1 if scenario=='seek_high' else 0
  elif x==0x08964aa8:
   assert r[4]==fd and r[6]==128;reads+=1
   slot=id+1 if scenario=='row_wrong' or (scenario=='row_once' and attempt==1) else id
   if slot==COUNT:slot=0
   q=bytearray(elf[BANK+slot*128:BANK+(slot+1)*128]);
   if scenario=='bad_marker':q[0]=9
   if scenario=='no_nul':q[3:124]=b'A'*121
   for i,v in enumerate(q):put(r[5]+i,v,1)
   r[2]=127 if scenario=='short_read' else 128
  elif x==0x08964ac0:assert r[4]==fd;closes+=1;r[2]=0
  else:raise AssertionError(hex(x))
 while pc!=0x08d3fec4:
  w=words[(pc-BASE)//4];t=ex(w,pc)
  if t is None:pc+=4;continue
  assert ex(words[(pc+4-BASE)//4],pc+4) is None
  if (w>>26)==3:syscall(t);pc=r[31]
  else:pc=t
 assert all(r[i]==orig[i] for i in range(32) if i not in (12,13));assert (hi,lo)==(0x12345678,0x87654321)
 result=bytes(get(a,1) for a in range(r[12],r[13]+1));success=scenario in ('ok','seek_once','row_once')
 expected=elf[BANK+id*128+3:BANK+(id+1)*128].split(b'\0')[0]+b'\0' if success else b'?\0'
 assert result==expected,(id,scenario,result,expected)
 assert get(0x08d40700,4)==(0 if success else 1)
 assert attempt==(1 if scenario=='ok' else 2),(scenario,attempt)
 return {'attempts':attempt,'reads':reads,'closes':closes,'success':success}
if __name__=='__main__':
 for i in range(COUNT):run(i)
 cases={k:run(1223,k) for k in ('ok','open_fail','seek_wrong','seek_high','seek_once','row_wrong','row_once','short_read','bad_marker','no_nul')}
 q={'mips_instruction_emulation':True,'all_rows_passed':COUNT,'fault_injection':cases,'io_syscalls_simulated':True};print(json.dumps(q),flush=True);(OUTPUT/'A09AO_MIPS_QA.json').write_text(json.dumps(q,indent=2)+'\n')
