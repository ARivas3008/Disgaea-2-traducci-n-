"""Exercise actual emitted MIPS helper. Native width and renderer are stubbed
at their ABI boundary; all helper instructions and delay slots interpreted."""
import pathlib,struct,json,sys,math
from itemfit import width,make_item_helper
e=pathlib.Path(sys.argv[1]).read_bytes();h,labels,table=make_item_helper(0x8d47370,e);assert e[0x38bff0:0x38bff0+len(h)]==h
Q=lambda x:x&0xffffffff
def run(entry,s,caller):
 mem={};rr=[0]*32;fp=[0.0]*32;fp[12]=fp[13]=1.0
 ss=0x09ff0000;ptr=0x09fa0000;ra=0x08900000
 for i,x in enumerate(s+b'\0'+b'\0'*8):mem[ptr+i]=x
 args=[27,57,51111,0x8973fa4,ptr,8,0,0]
 for i,x in enumerate(args,4):rr[i]=x
 rr[29]=ss;rr[31]=ra
 for i in range(4):mem[ss+76+i]=(caller>>(8*i))&255
 calls=0
 def read(ad,n):
  if 0x08d45c00<=ad<0x08d45c00+0x2104:
   off=0x38a880+ad-0x08d45c00;return int.from_bytes(e[off:off+n],'little')
  return sum(mem.get(ad+i,0)<<(i*8) for i in range(n))
 def write(ad,v,n):
  for i in range(n):mem[ad+i]=(v>>(i*8))&255
 def step(pc):
  w=read(pc,4);op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;sa=(w>>6)&31;fn=w&63;imm=w&65535;si=imm if imm<32768 else imm-65536;go=None
  if op==0:
   if fn==0:rr[rd]=Q(rr[rt]<<sa)
   elif fn==33:rr[rd]=Q(rr[rs]+rr[rt])
   elif fn==43:rr[rd]=int(rr[rs]<rr[rt])
   else:raise ValueError(hex(w))
  elif op==9:rr[rt]=Q(rr[rs]+si)
  elif op==11:rr[rt]=int(rr[rs]<Q(si))
  elif op==13:rr[rt]=rr[rs]|imm
  elif op==15:rr[rt]=imm<<16
  elif op in (35,36,37):rr[rt]=read(Q(rr[rs]+si),{35:4,36:1,37:2}[op])
  elif op==43:write(Q(rr[rs]+si),rr[rt],4)
  elif op in (4,5):
   if (rr[rs]==rr[rt])==(op==4):go=pc+4+4*si
   else:go=pc+8
  elif op in (2,3):
   if op==3:rr[31]=pc+8
   go=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
  elif op==17:
   if rs==4:fp[rd]=rr[rt]
   elif rs==20 and fn==32:fp[sa]=float(fp[rd])
   elif rs==16 and fn==3:fp[sa]=fp[rd]/fp[rt]
   else:raise ValueError(hex(w))
  else:raise ValueError(hex(w))
  rr[0]=0;return go
 pc=labels[entry]
 for _ in range(300):
  if pc==0x088a84e0:
   assert rr[4:12]==args and rr[29]==ss and rr[31]==ra and fp[13]==1
   return fp[12],calls
  if pc==0x08912280:
   assert rr[4]==ptr
   calls+=1;rr[2]=width(e,s);pc=rr[31]
   for i in range(4,16):rr[i]=0xdeadbeef
   continue
  nxt=step(pc)
  if nxt is None:pc+=4
  else:assert step(pc+4) is None;pc=nxt
 raise RuntimeError('instruction limit')

cases=0
for caller in (0x0891038c,0x08910c1c,0x08999999):
 for i,w in enumerate(table,610):
  scale,calls=run('item_header',f'~@{i:04d}@~'.encode(),caller)
  assert calls==0 and math.isclose(scale,min(1,145/w) if caller!=0x08999999 else 1)
  cases+=1
 for raw in (b'Tablilla del d\xf0Abil',b'Guantes de pacotilla',b'Extracto de tortuga de caparaz\xf0Cn blando',b''):
  scale,calls=run('item_header',raw,caller);w=width(e,raw)
  if caller!=0x08999999:assert calls==1 and math.isclose(scale,min(1,145/w) if w else 1)
  else:assert calls==0 and scale==1
  cases+=1
print(f'{cases} MIPS helper cases passed (scope, arguments, RA, SP, vertical scale).')
