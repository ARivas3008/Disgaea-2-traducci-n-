from pathlib import Path
import struct,json,math
from unicorn import *
from unicorn.mips_const import *
from fix_panels import build, N,NS
from fit import width
E=Path('A09V.elf').read_bytes();S=Path('senator.dat').read_bytes();D=Path('InProgramTxtDB.dat').read_bytes();B,R=build(E,S,D)
assert B==Path('A09W.elf').read_bytes()
def addr(key):return int(R[key],16)
def cpu(blob):
 u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0x8800000,0x800000)
 ph=struct.unpack_from('<I',blob,28)[0];num=struct.unpack_from('<H',blob,44)[0]
 for i in range(num):
  t,o,v,_,n,m,*_=struct.unpack_from('<8I',blob,ph+32*i)
  if t==1:u.mem_write(v,blob[o:o+n])
 return u
U=cpu(B);RET=0x8801000;BUF=0x8ef0000;DATA=0x8f00000;STACK=0x8ff0000;NBASE=0x8cb1d66
U.mem_write(DATA,S[8:]);U.mem_write(0x8ce519c,struct.pack('<I',DATA))
R0=UC_MIPS_REG_ZERO
def wr(r,v):U.reg_write(r,v)
def rd(r):return U.reg_read(r)
def read(a,n):return bytes(U.mem_read(a,n))
def run(a,end=RET):
 wr(UC_MIPS_REG_RA,RET);wr(UC_MIPS_REG_SP,STACK)
 U.emu_start(a,end,count=100000)
def rw(a):return struct.unpack('<I',read(a,4))[0]
cases=[S[9+i*64:9+i*64+24].split(b'\0')[0] for i in range(NS)]
def marker(i):return cases[i] if cases[i].startswith(b'~@') else ('~@%04d@~'%(N+i)).encode()
for i in range(NS):
 for key,s in [('senator_copy_va',DATA+i*64+1),('legacy_copy_va',NBASE+i*32)]:
  U.mem_write(BUF,b'X'*32);wr(UC_MIPS_REG_A0,BUF);wr(UC_MIPS_REG_A1,s);run(addr(key))
  assert read(BUF,9)==marker(i)+b'\0' and read(BUF+9,23)==b'X'*23,(i,key,read(BUF,32))
print('copy 128 cases, native strcpy preserves adjacent fields',flush=True)
# Width all original and additional IDs; intercept fallback (original 102).
falls=[]
def w_hook(u,a,size,x):
 if a==0x8912280:falls.append(True);u.emu_stop()
h=U.hook_add(UC_HOOK_CODE,w_hook)
T=0x8d497c0
for i in range(N+NS):
 orig=struct.unpack_from('<H',E,0x1bd8c0+2*i)[0] if i<N else width(E, cases[i-N] if not cases[i-N].startswith(b'~@') else E[0x18f000+int(cases[i-N][2:6])*112:][:112].split(b'\0')[0])
 U.mem_write(BUF,('~@%04d@~'%i).encode()+b'\0');wr(UC_MIPS_REG_A0,BUF);falls.clear();run(0x8921530)
 assert (bool(falls) if orig==65535 else (not falls and rd(UC_MIPS_REG_V0)==orig)),(i,orig,falls,rd(UC_MIPS_REG_V0))
for v in [b'~@1747@~',b'~@9999@~',b'~@x000@~',b'direct',b'~@0001@~ suffix']:
 U.mem_write(BUF,v+b'\0');wr(UC_MIPS_REG_A0,BUF);falls.clear();run(0x8921530);assert falls,v
U.hook_del(h);print('width 1747 IDs and 5 invalid/direct cases',flush=True)
# Test branch at the real renderer site. Do not execute graphical engine.
hits=[]
def disp(u,a,size,x):
 if a in (0x8d443a8,0x8d444b8,0x8d44634):hits.append(a);u.emu_stop()
h=U.hook_add(UC_HOOK_CODE,disp)
for i in list(range(N+NS))+[1747,9999]:
 hits.clear();wr(UC_MIPS_REG_T2,i);wr(UC_MIPS_REG_FP,BUF);U.mem_write(STACK+0x240,b'\0'*4);run(0x8d444ac)
 exp=0x8d444b8 if i<N else 0x8d443a8 if i<N+NS else 0x8d44634
 assert hits==[exp],(i,hits)
 if N<=i<N+NS:
  assert rd(UC_MIPS_REG_FP)==DATA+64*(i-N)+1 and rw(STACK+0x240)==BUF+8
U.hook_del(h);print('renderer dispatch 1749 cases',flush=True)
# True proportional direct-width routine; validate the actual draw wrapper
# with the renderer entry intercepted, preserving arguments and scale.
def f(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def fl(v):return struct.unpack('<f',struct.pack('<I',v&0xffffffff))[0]
calls=[]
def draw(u,a,size,x):
 if a==0x88a84e0:
  calls.append((rd(UC_MIPS_REG_A0),rd(UC_MIPS_REG_A1),rd(UC_MIPS_REG_T0),fl(rd(UC_MIPS_REG_F12)),fl(rd(UC_MIPS_REG_F13))))
  u.emu_stop()
h=U.hook_add(UC_HOOK_CODE,draw)
for i in range(NS):
 calls.clear();wr(UC_MIPS_REG_A0,47);wr(UC_MIPS_REG_A1,26);wr(UC_MIPS_REG_T0,NBASE+32*i);wr(UC_MIPS_REG_F12,f(1));wr(UC_MIPS_REG_F13,f(1));run(addr('senator_draw_va'))
 s=cases[i];resolved=s if not s.startswith(b'~@') else E[0x18f000+int(s[2:6])*112:][:112].split(b'\0')[0];w=width(E,resolved)
 assert len(calls)==1 and calls[0][:3]==(47,26,DATA+32*2*i+1) and abs(calls[0][3]-min(1.,220/w))<0.001 and calls[0][4]==1,(i,w,calls)
U.hook_del(h);print('senator draw 64 cases, full names and selective scaling',flush=True)
# Pair renderer: mock only actual graphics, first draw label and second draw
# formatted value. The positional math and width lookup are native code.
calls=[]
def draw_pair(u,a,size,x):
 if a==0x88a84e0:
  calls.append((rd(UC_MIPS_REG_A0),rd(UC_MIPS_REG_A1),rd(UC_MIPS_REG_T0)))
  u.reg_write(UC_MIPS_REG_PC,rd(UC_MIPS_REG_RA))
h=U.hook_add(UC_HOOK_CODE,draw_pair)
for value in (b'100%',b'88%',b'0%',b'10',b'0 veces',b'99999 veces'):
 U.mem_write(BUF,value+b'\0');U.mem_write(BUF+100,b'Label\0');calls.clear()
 for r,v in [(UC_MIPS_REG_A0,28),(UC_MIPS_REG_A1,40),(UC_MIPS_REG_A2,0),(UC_MIPS_REG_A3,254),(UC_MIPS_REG_T0,0),(UC_MIPS_REG_T1,BUF+100),(UC_MIPS_REG_T2,BUF)]:wr(r,v)
 run(addr('pair_draw_va'))
 assert calls==[(28,40,BUF+100),(282-width(E,value),40,BUF)],(value,calls)
U.hook_del(h);print('pair layout 6 cases: native code aligned values',flush=True)
print('PASS')
