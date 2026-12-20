#!/usr/bin/env python3
"""A09I: narrowly scoped GE final black overlay depth guard, based on A09H.
No proprietary ROM bytes in this script; all applied against verified inputs.
"""
import struct,hashlib,pathlib,json,sys
P=pathlib.Path(__file__).resolve().parent
SHA=lambda b:hashlib.sha256(b).hexdigest()
HOOK=0x08835504
CAVE=0x08d40800
FILE=0x38cca0
R={x:i for i,x in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def rr(fn,d,s,t=0,sh=0):return (R[s]<<21)|(R[t]<<16)|(R[d]<<11)|(sh<<6)|fn
class ASM:
 def __init__(self):self.words=[];self.labels={};self.fix=[]
 def emit(self,v):self.words.append(v&0xffffffff)
 def label(self,n):self.labels[n]=len(self.words)
 def imm(self,op,t,s,i):self.emit((op<<26)|(R[s]<<21)|(R[t]<<16)|(i&65535))
 def li(self,r,n):self.imm(15,r,'zero',n>>16);self.imm(13,r,r,n)
 def mem(self,op,t,off,s):self.imm(op,t,s,off)
 def add(self,d,s,t):self.emit(rr(33,d,s,t))
 def sub(self,d,s,t):self.emit(rr(35,d,s,t))
 def sltu(self,d,s,t):self.emit(rr(43,d,s,t))
 def shift(self,fn,d,t,sh):self.emit(rr(fn,d,'zero',t,sh))
 def branch(self,op,s,t,l):self.fix.append((len(self.words),l,'branch'));self.imm(op,t,s,0);self.emit(0)
 def b(self,l):self.branch(4,'zero','zero',l)
 def eq(self,s,t,l):self.branch(4,s,t,l)
 def ne(self,s,t,l):self.branch(5,s,t,l)
 def tableaddr(self,r,label):
  self.fix.append((len(self.words),label,'address'));self.li(r,0)
 def jump(self,addr):self.emit(0x08000000|((addr>>2)&0x3ffffff));self.emit(0)
 def finish(self):
  for i,l,k in self.fix:
   n=self.labels[l]
   if k=='branch':self.words[i]|=(n-i-1)&65535
   else:
    a=CAVE+4*n;self.words[i]|=a>>16;self.words[i+1]|=a&65535
  return struct.pack('<%dI'%len(self.words),*self.words)
def code():
 a=ASM();I=a.imm;M=a.mem
 # Preserve all scratch registers and original submit arguments. No calls, no GPU globals.
 I(9,'sp','sp',-32)
 for i in range(8):M(43,'t'+str(i),i*4,'sp')
 # Only the two known list buffers and a bounded, aligned byte length.
 a.li('t0',0x0898da00);a.eq('s0','t0','baseok')
 a.li('t0',0x089b5a00);a.ne('s0','t0','exit')
 a.label('baseok')
 I(12,'t0','v0',3);a.ne('t0','zero','exit')
 I(11,'t0','v0',144);a.ne('t0','zero','exit')
 a.li('t0',0x28001);a.sltu('t0','v0','t0');a.eq('t0','zero','exit')
 a.add('t0','s0','v0') # end
 M(35,'t1',-4,'t0');a.li('t2',0x0c000000);a.ne('t1','t2','exit')
 M(35,'t1',-8,'t0');a.li('t2',0x0f000000);a.ne('t1','t2','exit')
 # Final draw only. Search at most 512 bytes from end, never read before start.
 I(9,'t1','t0',-512);I(9,'t2','s0',32);a.sltu('t3','t1','t2');a.eq('t3','zero','scaninit');a.add('t1','t2','zero')
 a.label('scaninit');I(9,'t0','t0',-24)
 a.label('scan');a.sltu('t3','t0','t1');a.ne('t3','zero','exit')
 M(35,'t3',0,'t0');a.shift(2,'t4','t3',24);I(9,'t5','zero',4);a.eq('t4','t5','prim')
 I(9,'t0','t0',-4);a.b('scan')
 a.label('prim');a.li('t4',0x04040004);a.ne('t3','t4','exit')
 # Compare command block exactly; VADDR is variable and separately checked.
 I(9,'t1','t0',-32);a.tableaddr('t2','signature');I(9,'t3','zero',14)
 a.label('sigloop');M(35,'t4',0,'t1');M(35,'t5',0,'t2')
 a.eq('t5','zero','vaddr');a.ne('t4','t5','exit');a.b('signext')
 a.label('vaddr');a.shift(2,'t6','t4',24);I(9,'t7','zero',1);a.ne('t6','t7','exit')
 # BASE fixed 0x08000000, 10-byte stride: u,v,x,y,z, unsigned 16 bit.
 a.shift(0,'t6','t4',8);a.shift(2,'t6','t6',8);a.li('t7',0x08000000);a.emit(rr(37,'t6','t6','t7'))
 I(12,'t7','t6',1);a.ne('t7','zero','exit')
 a.li('t7',0x08800000);a.sltu('t7','t6','t7');a.ne('t7','zero','exit')
 a.li('t7',0x09ffffd9);a.sltu('t7','t6','t7');a.eq('t7','zero','exit')
 # Verify actual full-screen positions and extreme Z (ignore disabled texture coords).
 # Efficient checks: expected X/Y packed in table, halfwords checked individually.
 a.tableaddr('t7','coords');I(9,'t6','t6',4)
 a.label('coordloop');M(37,'t4',0,'t7');M(37,'t5',0,'t6');a.ne('t4','t5','exit')
 M(37,'t4',2,'t7');M(37,'t5',2,'t6');a.ne('t4','t5','exit')
 M(37,'t5',4,'t6');I(13,'t4','zero',65535);a.ne('t4','t5','exit')
 I(9,'t7','t7',4);I(9,'t6','t6',10)
 # fourth coordinate table entry followed by marker 0xffff0000
 M(37,'t4',2,'t7');I(13,'t5','zero',65535);a.ne('t4','t5','coordloop')
 a.label('signext');I(9,'t1','t1',4);I(9,'t2','t2',4);I(9,'t3','t3',-1);a.ne('t3','zero','sigloop')
 # Require last prior TEXFILTER = same value and last prior ZTESTENABLE = enabled.
 # SCAN only after a qualifying final overlay, list command buffer consists of GE words.
 I(9,'t1','t0',-36);I(9,'t2','zero',0);I(9,'t3','zero',0)
 a.label('prior');a.sltu('t4','t1','s0');a.ne('t4','zero','exit')
 M(35,'t4',0,'t1');a.shift(2,'t5','t4',24)
 I(9,'t6','zero',0x23);a.ne('t5','t6','checkfilter');a.ne('t2','zero','checkdone')
 a.li('t6',0x23000001);a.ne('t4','t6','exit');I(9,'t2','zero',1);a.b('checkdone')
 a.label('checkfilter');I(9,'t6','zero',0xc6);a.ne('t5','t6','checkdone');a.ne('t3','zero','checkdone')
 a.li('t6',0xc6000101);a.ne('t4','t6','exit');I(9,'t3','zero',1)
 a.label('checkdone');a.emit(rr(36,'t4','t2','t3'));a.ne('t4','zero','apply')
 I(9,'t1','t1',-4);a.b('prior')
 a.label('apply')
 a.li('t4',0x23000000);M(43,'t4',-32,'t0');I(13,'t4','t4',1);M(43,'t4',12,'t0')
 a.label('exit')
 for i in range(8):M(35,'t'+str(i),i*4,'sp')
 I(9,'sp','sp',32)
 # displaced instructions, then untouched original enqueue function
 a.emit(0x3c030897);a.emit(0x8c632394);a.jump(HOOK+8)
 a.label('signature')
 for w in [0xc6000101,0x1e000000,0x53000000,0x55000000,0x580000fe,0x12800102,0x10080000,0,0x04040004,0x53000007,0x1e000001,0xc6000101,0x55ffffff,0x580000ff]:a.emit(w)
 a.label('coords')
 for x,y in [(0,0),(480,0),(0,272),(480,272),(0,65535)]:a.emit((y<<16)|x)
 return a.finish()
def main():
 e=bytearray((P/'eboot_h.elf').read_bytes());ph=struct.unpack_from('<I',e,28)[0];n=struct.unpack_from('<H',e,44)[0]
 assert ph==0x38cc00 and n==4
 off=HOOK-0x08803fac;assert e[off:off+8]==bytes.fromhex('9708033c9423638c')
 c=code();print('code bytes',len(c));assert FILE+len(c)<=0x38d000 and CAVE+len(c)<=0x08d41000
 assert not any(e[ph+128:FILE+len(c)])
 # Insert a sorted PT_LOAD in the existing mapped address envelope. No increase to heap/image bounds.
 prev=bytes(e[ph+64:ph+128]);e[ph+96:ph+160]=prev
 e[ph+64:ph+96]=struct.pack('<8I',1,FILE,CAVE,0,len(c),len(c),5,16)
 struct.pack_into('<H',e,44,5)
 e[FILE:FILE+len(c)]=c
 h=struct.pack('<II',0x08000000|((CAVE>>2)&0x3ffffff),0);e[off:off+8]=h
 (P/'eboot_i.elf').write_bytes(e)
 (P/'ram_edits.json').write_text(json.dumps([[HOOK,h.hex()],[CAVE,c.hex()]],indent=2))
 print('H hook',hex(HOOK),'new segment',hex(CAVE),hex(FILE),'EBOOT SHA',SHA(e))
if __name__=='__main__':main()
