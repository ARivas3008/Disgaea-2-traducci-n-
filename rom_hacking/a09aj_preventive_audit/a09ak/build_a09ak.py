#!/usr/bin/env python3
"""A09AK: scope the draw-budget correction to the creation selector.
Build from verified original JP + A09AJ cumulative VCDIFF; no game assets embedded.
Only one native call-site block is replaced; all translated strings stay identical.
"""
import argparse, hashlib, json, mmap, pathlib, struct
JP_SHA="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
AJ_SHA="a50346d8e42047ce6e6812725cbb8a7e17049f4e366d28837be440921997e2c4"
ELF_ISO=0x33341800
START,END=0x130364,0x130604
LOAD_BIAS=0x08803fac
NATIVE_DRAW=0x088a84e0
RESERVE_NODES=180
RESERVE_BYTES=0x4000
BASE_PATCH_SHA="0af9984b68029e4234002cffc5404a80deb64381f9bda4451fb941b0ad039739"
BLOCK_SHA="f7f5f54c5947ca07478299e529c5a5e292ae25d94dbfb30ac4960b0912a00bbb"
def sha(x):return hashlib.sha256(x).hexdigest()
R={n:i for i,n in enumerate("z at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra".split())}
class Asm:
 def __init__(self):self.w=[];self.labels={};self.fix=[]
 def emit(self,w):self.w.append(w)
 def label(self,n):assert n not in self.labels;self.labels[n]=len(self.w)
 def imm(self,op,t,s,k):self.emit((op<<26)|(R[s]<<21)|(R[t]<<16)|(k&65535))
 def addi(self,t,s,k):self.imm(9,t,s,k)
 def li(self,t,k):self.addi(t,"z",k)
 def lui(self,t,k):self.imm(15,t,"z",k)
 def ori(self,t,s,k):self.imm(13,t,s,k)
 def lw(self,t,k,s):self.imm(35,t,s,k)
 def sw(self,t,k,s):self.imm(43,t,s,k)
 def r(self,fn,d,s,t):self.emit((R[s]<<21)|(R[t]<<16)|(R[d]<<11)|fn)
 def addu(self,d,s,t):self.r(33,d,s,t)
 def subu(self,d,s,t):self.r(35,d,s,t)
 def sltu(self,d,s,t):self.r(43,d,s,t)
 def sll(self,d,t,k):self.emit((R[t]<<16)|(R[d]<<11)|(k<<6))
 def sltiu(self,t,s,k):self.imm(11,t,s,k)
 def br(self,op,s,t,lab):self.fix.append((len(self.w),lab));self.emit((op<<26)|(R[s]<<21)|(R[t]<<16))
 def beq(self,s,t,lab):self.br(4,s,t,lab)
 def bne(self,s,t,lab):self.br(5,s,t,lab)
 def b(self,lab):self.beq("z","z",lab)
 def nop(self):self.emit(0)
 def jal(self,va):self.emit(0x0c000000|((va>>2)&0x3ffffff))
 def finish(self):
  for i,l in self.fix:
   rel=self.labels[l]-i-1;assert -32768<=rel<=32767;self.w[i]|=rel&65535
  assert len(self.w)*4<=END-START
  return struct.pack("<"+"I"*len(self.w),*self.w).ljust(END-START,b"\0")
def assemble():
 a=Asm()
 # A separate stack frame avoids overwriting any original locals or saved registers.
 a.addi("sp","sp",-0x40)
 for i,s in enumerate(("s1","s2","s3","s4","s5","s6","s7")): a.sw(s,4*i,"sp")
 a.lui("v0",0x08ae);a.lw("s3",0x6a8c,"v0") # node counter before foreground
 a.lw("v1",0x6ab0,"v0");a.sll("v1","v1",4);a.addi("v0","v0",0x6a90);a.addu("s7","v0","v1")
 a.lw("s4",4,"s7") # initial arena cursor
 a.li("s1",0)
 a.label("pass");a.li("s2",0)
 a.label("line")
 a.lui("v0",0x3f80);a.emit(0x44826000);a.emit(0x46006346) # native f12=f13=1.0
 a.li("a0",75);a.li("a1",208);a.sll("t0","s2",4);a.addu("a1","a1","t0");a.addu("a1","a1","s2")
 a.ori("a2","z",0xc80b);a.lui("a3",0x0897);a.addi("a3","a3",0x3fa4)
 a.beq("s1","z","draw");a.nop()
 a.ori("a2","z",0xc7a7);a.addi("a3","sp",0xe0) # original sp+0xa0
 a.li("v0",1);a.beq("s1","v0","right");a.nop()
 a.li("v0",2);a.beq("s1","v0","left");a.nop()
 a.li("v0",3);a.beq("s1","v0","down");a.nop()
 a.b("draw");a.addi("a1","a1",-1)
 a.label("right");a.b("draw");a.addi("a0","a0",2)
 a.label("left");a.b("draw");a.addi("a0","a0",-2)
 a.label("down");a.addi("a1","a1",1)
 a.label("draw")
 a.sll("t0","s2",5);a.sll("v0","s2",4);a.addu("t0","t0","v0");a.sll("v0","s2",1);a.addu("t0","t0","v0");a.addu("t0","t0","s0")
 a.li("t1",8);a.jal(NATIVE_DRAW);a.r(33,"t2","z","z")
 a.addi("s2","s2",1);a.sltiu("v0","s2",3);a.bne("v0","z","line");a.nop()
 # All three main lines now exist before any expensive outlines are attempted.
 a.bne("s1","z","next");a.nop()
 a.lui("v0",0x08ae);a.lw("v0",0x6a8c,"v0");a.subu("s5","v0","s3")
 a.lw("v0",4,"s7");a.subu("s6","v0","s4")
 a.label("next");a.addi("s1","s1",1)
 a.li("v0",5);a.beq("s1","v0","done");a.nop()
 # Contours are symmetric pairs: only start a pair if both complete passes fit.
 a.li("v0",1);a.beq("s1","v0","budget");a.nop()
 a.li("v0",3);a.bne("s1","v0","pass");a.nop()
 a.label("budget")
 a.lui("v0",0x08ae);a.lw("v0",0x6a8c,"v0");a.sll("t0","s5",1);a.addu("v0","v0","t0")
 a.sltiu("v0","v0",900-RESERVE_NODES+1);a.beq("v0","z","done");a.nop()
 a.lw("v0",8,"s7");a.lw("t0",4,"s7");a.subu("v0","v0","t0");a.sll("t0","s6",1);a.addi("t0","t0",RESERVE_BYTES)
 a.sltu("v0","v0","t0");a.bne("v0","z","done");a.nop()
 a.b("pass");a.nop()
 a.label("done")
 for i,s in enumerate(("s1","s2","s3","s4","s5","s6","s7")):a.lw(s,4*i,"sp")
 a.addi("sp","sp",0x40)
 # Fall through the original continuation. No global renderer/heap changes.
 return a.finish()
def varint(b,p):
 n=0
 while True:
  x=b[p];p+=1;n=(n<<7)|(x&127)
  if not x&128:return n,p
def windows(d):
 assert d[:5]==bytes.fromhex("d6c3c40000")
 p=5;t=0
 while p<len(d):
  kind=d[p];p+=1;assert kind in (0,1)
  if kind:source_len,p=varint(d,p);source_start,p=varint(d,p)
  else:source_len=source_start=0
  size,p=varint(d,p);end=p+size;target_len,p=varint(d,p);assert d[p]==0;p+=1
  data_len,p=varint(d,p);inst_len,p=varint(d,p);addr_len,p=varint(d,p)
  data_pos=p;ins=p+data_len;ip=ins;addr=ins+inst_len;ap=addr;start=t
  assert addr+addr_len==end
  spans=[]
  while ip<addr:
   op=d[ip];ip+=1;assert op in (1,19)
   length,ip=varint(d,ip)
   if op==1:spans.append((t,length,data_pos,None));data_pos+=length
   else:
    off,ap=varint(d,ap);assert kind and off+length<=source_len
    spans.append((t,length,None,source_start+off))
   t+=length
  assert data_pos==ins and ip==addr and ap==end and t-start==target_len
  yield spans;p=end
 assert p==len(d)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("jp",type=pathlib.Path);ap.add_argument("aj_delta",type=pathlib.Path);ap.add_argument("output",type=pathlib.Path);ap.add_argument("--iso",type=pathlib.Path);a=ap.parse_args()
 d=a.aj_delta.read_bytes();assert sha(d)==BASE_PATCH_SHA
 new=assemble();p=ELF_ISO+START;q=ELF_ISO+END
 spans=[(t,n,v,s) for win in windows(d) for t,n,v,s in win if t<q and t+n>p]
 assert len(spans)==1
 t,n,v,s=spans[0];assert v is not None and t<=p<q<=t+n
 v+=p-t;assert sha(d[v:v+len(new)])==BLOCK_SHA
 fixed=d[:v]+new+d[v+len(new):];assert len(d)==len(fixed)
 assert list(windows(d))==list(windows(fixed))
 h0=hashlib.sha256();h1=hashlib.sha256();modified=0
 with a.jp.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as orig:
  assert sha(orig)==JP_SHA;dest=a.iso.open("wb") if a.iso else None
  try:
   for win in windows(d):
    for t,n,o,s in win:
     old=d[o:o+n] if o is not None else orig[s:s+n]
     changed=fixed[o:o+n] if o is not None else old
     if old!=changed:
      assert t<=p<q<=t+n and old[:p-t]==changed[:p-t] and old[q-t:]==changed[q-t:]
      modified+=1
     h0.update(old);h1.update(changed)
     if dest:dest.write(changed)
  finally:
   if dest:dest.close()
 assert h0.hexdigest()==AJ_SHA and modified==1
 a.output.write_bytes(fixed)
 qa=dict(version="A09AK",original_sha256=JP_SHA,parent_iso_sha256=AJ_SHA,parent_delta_sha256=BASE_PATCH_SHA,target_iso_sha256=h1.hexdigest(),xdelta_sha256=sha(fixed),xdelta_bytes=len(fixed),changed_range=[hex(p),hex(q)],old_block_sha256=BLOCK_SHA,new_block_sha256=sha(new),node_capacity=900,arena_bytes=65536,node_reserve=RESERVE_NODES,arena_reserve_bytes=RESERVE_BYTES,all_other_bytes_equal=True,render_scope="creation selector only; main text first and symmetric optional outline pairs",text_changed=False)
 a.output.with_suffix(".qa.json").write_text(json.dumps(qa,indent=2)+"\n");print(json.dumps(qa,indent=2))
if __name__=="__main__":main()
