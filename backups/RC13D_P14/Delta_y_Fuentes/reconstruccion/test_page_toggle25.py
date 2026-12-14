#!/usr/bin/env python3
"""Interpret emitted P14 update instructions with delay slots and mocked native calls.
Usage: python test_page_toggle25.py [plan.json]
This does not certify input producer, audio playback or live PPSSPP behavior.
"""
import struct,json,sys
from pathlib import Path
plan=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"patcher/menus/page_toggle25_plan.json"
plan=json.loads(plan.read_text())
payload=bytes.fromhex(plan["payload"])
base=0x08d41000+plan["old_size"]
addresses={"update":base,"init":base+252,"state":base+272}
# independent lightweight emulator of emitted update code; external native calls mocked only.
import collections
def sim(mem,button=0,close=0,entry='update',classid=1):
 regs=[0]*32; regs[16]=close;regs[29]=0x09ff0000;regs[31]=0x08926094
 pc=addresses[entry]; events=[]
 def rr(x):return regs[x]
 def simple(w):
  op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;imm=w&65535;si=imm if imm<32768 else imm-65536
  if w==0:pass
  elif op==9:regs[rt]=(rr(rs)+si)&0xffffffff
  elif op==11:regs[rt]=int(rr(rs)<(si&0xffffffff))
  elif op==15:regs[rt]=imm<<16
  elif op==13:regs[rt]=rr(rs)|imm
  elif op==14:regs[rt]=rr(rs)^imm
  elif op==35:regs[rt]=mem.get((rr(rs)+si)&0xffffffff,0)
  elif op==37:regs[rt]=mem.get((rr(rs)+si)&0xffffffff,0)&65535
  elif op==43:mem[(rr(rs)+si)&0xffffffff]=rr(rt)
  elif op==0 and w&63==33:regs[rd]=(rr(rs)+rr(rt))&0xffffffff
  elif op==0 and w&63==43:regs[rd]=int(rr(rs)<rr(rt))
  elif op==0 and w&63==0:regs[rd]=(rr(rt)<<(w>>6&31))&0xffffffff
  else:raise Exception(hex(w))
  regs[0]=0
 def read(pc):return struct.unpack_from('<I',payload,pc-base)[0]
 for n in range(250):
  if pc in [0x08925694,0x0880e520]:
   assert regs[29]==0x09ff0000 and regs[31]==0x08926094 and regs[16]==close
   return events
  word=read(pc);op=word>>26;rs=word>>21&31;rt=word>>16&31;imm=word&65535;si=imm if imm<32768 else imm-65536
  if op in (2,3,4,5):
   if op in (2,3):
    dest=(pc+4)&0xf0000000|((word&0x3ffffff)<<2)
    if op==3:regs[31]=pc+8
   else:dest=pc+4+4*si if (rr(rs)==rr(rt))==(op==4) else pc+8
   simple(read(pc+4))
   if op==3:
    if dest==0x088f5124:regs[2]=0x09040000;mem[regs[2]]=classid
    elif dest==0x08912724:assert regs[4]==12;regs[2]=button
    elif dest==0x089126e0:events.append('consume')
    elif dest==0x08852ecc:assert regs[4]==9;events.append('sound9')
    else:raise Exception(hex(dest))
    # model native caller-clobbered regs after calls
    for k in list(range(3,16))+[24,25]:regs[k]=0xdeadbeef
    pc=regs[31]
   else:pc=dest
  else:simple(word);pc+=4
 raise Exception('timeout')
state=addresses['state']
sel=0x08d30000-13532;cnt=0x08d30000-13528;ls=0x08d30000-22564;un=0x08d30000-6648
mem={sel:0,cnt:39,ls:0x09010000,un:0x09020000}
for i in range(39):mem[0x09010000+4*i]=i;mem[0x09020000+4*i]=1
tests=0
def check(button,page,events,**kw):
 global tests
 a=sim(mem,button,**kw)
 assert a==events and mem.get(state+4,0)==page,(button,page,a,mem.get(state+4))
 tests+=1
for i in range(39):
 mem[sel]=i
 check(2,0,[]) # selected changed; first always
 check(0,0,[])
 check(2,1,['consume','sound9'],classid=i+1)
 for val in (1,3,1,0,0):check(val,1,[],classid=i+1)
 check(2,0,['consume','sound9'],classid=i+1)
 check(0,0,[])
# unknown and back
mem[sel]=0;check(0,0,[]);check(2,1,['consume','sound9'])
mem[sel]=1;mem[0x09020004]=0;check(0,0,[]);check(2,0,[])
mem[sel]=0;check(2,0,[]);check(0,0,[]);check(2,1,['consume','sound9'])
check(0,0,[],close=1);assert mem[state]==0
check(0,0,[]);check(2,1,['consume','sound9'])
check(0,0,[],entry='init');assert mem[state]==0
mem[sel]=39;check(2,0,[])
mem[sel]=0;check(0,0,[]);check(2,0,[],classid=40)
print('PASS',tests,'simulated frame cases')
