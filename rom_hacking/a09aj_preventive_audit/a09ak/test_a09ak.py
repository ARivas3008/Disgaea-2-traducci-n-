#!/usr/bin/env python3
"""Instruction-level test of the actual assembled selector block.
The unmodified native drawing call is stubbed using a controlled allocation profile.
This is not a PPSSPP visual test.
"""
import csv, json, pathlib, struct, sys, collections
from build_a09ak import *
MASK=0xffffffff
BASE=0x08ae0000; ARENA=0x09a00000
def run(costs,initial_count=100,initial_bytes=7200,extra_bytes=0):
 code=assemble();words=list(struct.unpack("<"+"I"*(len(code)//4),code));reg=[0]*32
 for i in range(1,32):reg[i]=0x12340000+i
 reg[R["sp"]]=0x09f00000;reg[R["s0"]]=0x09b10000
 initial=reg[:];mem={BASE+0x6a8c:initial_count,BASE+0x6ab0:0,BASE+0x6a94:ARENA+initial_bytes,BASE+0x6a98:ARENA+65532}
 calls=[];f={};steps=0;pc=0
 def get(n):return reg[n] if n else 0
 def setr(n,v):
  if n:reg[n]=v&MASK
 def signed(x):return x-65536 if x&0x8000 else x
 def step(w,allow_branch=True):
  op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;sa=w>>6&31;fun=w&63;imm=w&65535
  if w==0:return None
  if op==0:
   if fun==0:setr(rd,get(rt)<<sa)
   elif fun==33:setr(rd,get(rs)+get(rt))
   elif fun==35:setr(rd,get(rs)-get(rt))
   elif fun==43:setr(rd,int(get(rs)<get(rt)))
   else:raise AssertionError(hex(w))
  elif op==9:setr(rt,get(rs)+signed(imm))
  elif op==11:setr(rt,int(get(rs)<(signed(imm)&MASK)))
  elif op==13:setr(rt,get(rs)|imm)
  elif op==15:setr(rt,imm<<16)
  elif op==35:setr(rt,mem[get(rs)+signed(imm)])
  elif op==43:mem[get(rs)+signed(imm)]=get(rt)
  elif op==17:
   if w==0x44826000:f[12]=get(2)
   elif w==0x46006346:f[13]=f[12]
   else:raise AssertionError(hex(w))
  elif op in (4,5):
   assert allow_branch
   return ("branch",signed(imm) if (get(rs)==get(rt))==(op==4) else 1)
  elif op==3:
   assert allow_branch and ((w&0x3ffffff)<<2)==NATIVE_DRAW
   return ("call",None)
  else:raise AssertionError(hex(w))
  return None
 while pc<len(words):
  steps+=1;assert steps<3000
  w=words[pc];b=step(w)
  if b:
   assert pc+1<len(words)
   step(words[pc+1],False)
   if b[0]=="branch":pc+=1+b[1];continue
   assert f[12]==f[13]==0x3f800000
   x,y,z,col=(get(R[k]) for k in ("a0","a1","a2","a3"))
   line=(get(R["t0"])-initial[R["s0"]])//50;assert 0<=line<3
   assert get(R["t0"])==initial[R["s0"]]+line*50 and get(R["t1"])==8 and get(R["t2"])==0
   n=costs[line];old=mem[BASE+0x6a8c];oldptr=mem[BASE+0x6a94]
   # Native allocator caps at 900 entries and available 72-byte arena blocks.
   actual=min(n,900-old,(ARENA+65536-oldptr)//72)
   assert actual==n,("native allocation would drop glyphs",costs,initial_count,initial_bytes,calls)
   mem[BASE+0x6a8c]+=n;mem[BASE+0x6a94]+=n*72
   if extra_bytes:mem[BASE+0x6a94]+=extra_bytes
   calls.append((line,x,y,z,col))
   for i in list(range(2,16))+[24,25]:reg[i]=0xdead0000+i
   pc+=2;continue
  pc+=1
 assert reg[R["sp"]]==initial[R["sp"]] and all(reg[i]==initial[i] for i in range(16,24))
 # Exact original native coordinates, font, color and layer values. The only
 # allowable change is whole symmetric pass omission based on live capacity.
 assert len(calls) in (3,9,15)
 coords=[(0,0),(2,0),(-2,0),(0,1),(0,-1)]
 for i,(line,x,y,z,col) in enumerate(calls):
  p=i//3;assert line==i%3
  dx,dy=coords[p];assert (x,y)==(75+dx,208+17*line+dy)
  assert z==(0xc80b if p==0 else 0xc7a7)
  assert col==(0x08973fa4 if p==0 else initial[R["sp"]]+0xa0)
 if len(calls)>3:assert mem[BASE+0x6a8c]<=720 and ARENA+65532-mem[BASE+0x6a94]>=0x4000
 return dict(passes=len(calls)//3,final_nodes=mem[BASE+0x6a8c],arena_used=mem[BASE+0x6a94]-ARENA)
def main():
 rows=collections.defaultdict(list)
 for r in csv.DictReader(open(sys.argv[1])):rows[r["class_id"]].append(int(r["actual_bytes"]))
 cases=[]
 for g,c in rows.items():
  # Use bytes, INCLUDING spaces, as an upper bound on actual drawable glyphs.
  for baseline in (20,60,100,140,180,220,300):
   d=run(c,baseline,baseline*72);cases.append(dict(group=g,baseline=baseline,byte_upper_bound=sum(c),**d))
 # Explicit historical zombi regression and synthetic maximum native token size.
 for name,c in [("A09AI_zombie",[56,53,66]),("synthetic_111_each",[111]*3)]:
  for baseline in (20,60,100,140,180,220,300):
   d=run(c,baseline,baseline*72);cases.append(dict(group=name,baseline=baseline,byte_upper_bound=sum(c),**d))
 # Independent arena pressure: a low command count does not imply free arena.
 d=run([56,53,56],60,30000);cases.append(dict(group="arena_pressure",baseline=60,byte_upper_bound=165,**d))
 # Render on an otherwise nearly full scene: foreground remains, all contour
 # groups are rejected. This does not claim safety if foreground itself exceeds capacity.
 d=run([55,55,55],650,650*72);assert d["passes"]==1
 cases.append(dict(group="foreground_only",baseline=650,byte_upper_bound=165,**d))
 q=dict(test="assembled MIPS instruction interpretation; native draw stub",tests=len(cases),classes=len(rows),all_passed=True,pass_distribution=dict(collections.Counter(c["passes"] for c in cases)),cases=cases)
 pathlib.Path(sys.argv[2]).write_text(json.dumps(q,indent=2)+"\n");print({k:v for k,v in q.items() if k!="cases"})
if __name__=="__main__":main()
