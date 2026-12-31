#!/usr/bin/env python3
"""A09AY: strictly local number alignment; cumulative Japanese-source VCDIFF."""
import hashlib, json, mmap, pathlib, shutil, struct, sys
W=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(W))
from compose import compose
from vcdiff import windows
from iso9660 import iso_files
P=W/'a09ay'
AX='28a74342a8a9513ad6cd062f556241c1387de4a1a8eb222296d053e65e5d7f07'
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
DELTA='b1dd177eac17ad9c1034d8cb407e222efcb7cf848da86c28eb42b550e912ad5a'
PAIR=0x08d4aa20; NEW=0x08d4b10c; RENDER=0x088a84e0; SMALL=0x089158dc
def w(*x):return struct.pack('<%dI'%len(x),*x)
def sha(b):return hashlib.sha256(b).hexdigest()
def i(op,rs,rt,n):return (op<<26)|(rs<<21)|(rt<<16)|(n&65535)
def r(rs,rt,rd,fn,sh=0):return (rs<<21)|(rt<<16)|(rd<<11)|(sh<<6)|fn
def add(rt,rs,n):return i(9,rs,rt,n)
def mv(rd,rs):return r(rs,0,rd,33)
def lw(rt,rs,n):return i(35,rs,rt,n)
def lbu(rt,rs,n):return i(36,rs,rt,n)
def sll(rd,rt,n):return r(0,rt,rd,0,n)
def addu(rd,rs,rt):return r(rs,rt,rd,33)
def subu(rd,rs,rt):return r(rs,rt,rd,35)
def jal(a):return 0x0c000000|((a>>2)&0x3ffffff)
def j(a):return 0x08000000|((a>>2)&0x3ffffff)
class ASM:
 def __init__(self,base):self.base=base;self.c=[];self.labels={};self.br=[]
 def emit(self,*xs):self.c.extend(xs)
 def label(self,name):self.labels[name]=len(self.c)
 def branch(self,op,rs,rt,name,delay=0):
  self.br.append((len(self.c),op,rs,rt,name));self.emit(0,delay)
 def finish(self):
  for k,op,rs,rt,name in self.br:self.c[k]=i(op,rs,rt,self.labels[name]-k-1)
  return w(*self.c)
 def addr(self):return self.base+len(self.c)*4
def elf_segments(e):
 p=struct.unpack_from('<I',e,28)[0];n=struct.unpack_from('<H',e,44)[0]
 return [(p+32*k,struct.unpack_from('<8I',e,p+32*k)) for k in range(n)]
def offset(e,a):
 return next(o+a-v for _,(t,o,v,p,fs,ms,f,al) in elf_segments(e) if t==1 and v<=a<v+fs)
def read(e,a,n):return e[offset(e,a):offset(e,a)+n]
def patch_eboot(e):
 e=bytearray(e);before=bytes(e)
 # Duplicate existing pair label draw verbatim; the sole new path handles
 # the three unsigned decimal fields of senator detail.
 a=ASM(NEW)
 a.emit(*struct.unpack('<22I',read(e,PAIR,88))) # includes original label JAL+delay
 # s0=string, s1=palette, s2=column width, s3=depth, s4=y, s5=x
 # accumulate the exact decimal value and digit count in one pass.
 a.emit(mv(8,16),mv(9,0),mv(10,0))
 a.label('loop')
 a.emit(lbu(11,8,0))
 a.branch(4,11,0,'counted')
 a.emit(add(11,11,-48),sll(12,9,3),sll(9,9,1),addu(9,9,12),addu(9,9,11),add(10,10,1))
 a.branch(4,0,0,'loop',add(8,8,1))
 a.label('counted')
 # Nivel (y=34) is always <=9999; preserve its original large digits.
 # Counters use uint16. Participaciones ends at x426 in actual font
 # draw geometry: use compact digits at >=100 on that row, >=1000 for
 # Enem. derrot. Retain large digits in all other cases.
 a.emit(add(11,0,34))
 a.branch(4,20,11,'large')
 a.emit(add(11,0,51))
 a.branch(5,20,11,'defeated')
 a.emit(i(11,10,11,3)) # Participaciones: 1--2 digits large
 a.branch(4,0,0,'check')
 a.label('defeated')
 a.emit(i(11,10,11,4)) # Enem. derrot.: 1--3 digits large
 a.label('check')
 a.branch(5,11,0,'large')
 a.emit(addu(4,21,18),add(4,4,-8),add(5,20,3),mv(6,19),mv(7,17),mv(8,9),mv(9,0),jal(SMALL),add(10,0,8))
 a.branch(4,0,0,'epilogue')
 a.label('large')
 a.emit(sll(2,10,4),subu(2,2,10),addu(3,21,18),subu(4,3,2))
 a.emit(*struct.unpack('<10I',read(e,0x08d4aa88,40))) # scale=1, original numerical renderer & args
 a.label('epilogue')
 a.emit(*struct.unpack('<9I',read(e,0x08d4aab0,36)))
 PARTY=a.addr()
 # 08907c60 has two callers. Preserve the other path; inspect return saved
 # by that function, not our own return address.
 a.emit(lw(10,29,60),i(15,0,11,0x0895),i(13,11,11,0x20cc))
 a.branch(5,10,11,'old')
 a.emit(add(4,4,24),j(SMALL),add(10,0,8))
 a.label('old')
 a.emit(j(0x08853204),0)
 payload=a.finish()
 # Grow last executable PT_LOAD into verified zero file padding and
 # previously unmapped virtual memory; no change to existing VA targets.
 header,seg=elf_segments(e)[-1];t,o,v,p,fs,ms,flags,al=seg
 assert (v+fs,v+ms,flags)==(NEW,NEW,5)
 assert e[o+fs:o+fs+len(payload)]==bytes(len(payload))
 assert o+fs+len(payload)<0x1bfa00
 e[o+fs:o+fs+len(payload)]=payload
 struct.pack_into('<II',e,header+16,fs+len(payload),ms+len(payload))
 for addr in (0x08937ff0,0x08938030,0x08938070):
  k=offset(e,addr);assert e[k:k+4]==w(jal(PAIR));e[k:k+4]=w(jal(NEW))
 k=offset(e,0x08907dcc);assert e[k:k+4]==w(jal(0x08853204));e[k:k+4]=w(jal(PARTY))
 assert read(e,PAIR,180)==read(before,PAIR,180)
 # Further invariants including both callers, delay slots, and all surrounding bytes.
 assert read(e,0x089520c4,8)==read(before,0x089520c4,8)
 assert read(e,0x0894a91c,8)==read(before,0x0894a91c,8)
 edits=[(offset(e,x),4) for x in (0x08937ff0,0x08938030,0x08938070,0x08907dcc)]+[(header+16,8),(o+fs,len(payload))]
 for x,y in sorted(edits): assert 0<=x<x+y<=len(e)
 cut=0
 for x,n in sorted(edits): assert e[cut:x]==before[cut:x];cut=x+n
 assert e[cut:]==before[cut:]
 return bytes(e),edits,PARTY,len(payload)
def main():
 src=W/'JP.iso';parent=W/'A09AX.iso';target=W/'A09AY.iso'
 d=(W/'out/Disgaea2_RC13D_P21_A09AX_FULL_ISO_Experimental.xdelta').read_bytes()
 assert sha(d)==DELTA
 with src.open('rb') as f,parent.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as j0,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as old:
  assert sha(j0)==JP and sha(old)==AX
  files=iso_files(old);ep,el=files['/PSP_GAME/SYSDIR/EBOOT.BIN']
  e,edits,party,n=patch_eboot(old[ep:ep+el]);(W/'EBOOT_AY.BIN').write_bytes(e)
  changes=[(ep+x,e[x:x+l]) for x,l in edits]
  out=compose(d,changes)
  shutil.copyfile(parent,target)
  with target.open('r+b') as h:
   for p,b in changes:h.seek(p);h.write(b)
  with target.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as new:
   assert iso_files(new)==files
   pos=0;hh=hashlib.sha256()
   for win in windows(out):
    for t,z,o,s in win:
     assert t==pos;v=out[o:o+z] if o is not None else j0[s:s+z];assert v==new[t:t+z],(t,z);hh.update(v);pos+=z
   assert pos==len(new) and sha(new)==hh.hexdigest()
   cur=0
   for p,b in sorted(changes):assert old[cur:p]==new[cur:p];cur=p+len(b)
   assert old[cur:]==new[cur:]
   dest=W/'out/Disgaea2_RC13D_P21_A09AY_FULL_ISO_Experimental.xdelta'
   dest.write_bytes(out)
   report={'version':'A09AY','source_sha256':JP,'parent_iso_sha256':AX,'parent_patch_sha256':DELTA,'iso_sha256':hh.hexdigest(),'patch_sha256':sha(out),'patch_bytes':len(out),'full_target_verified':True,'only_iso_member_changed':'/PSP_GAME/SYSDIR/EBOOT.BIN','iso_editorial_and_media_unchanged':True,'DLC_unchanged':True,'party_wrapper':hex(party),'pair_wrapper':hex(NEW),'new_code_bytes':n,'eboot_changed_ranges':[(hex(x),l) for x,l in edits]}
   (P/'A09AY_STATIC_QA.json').write_text(json.dumps(report,indent=2)+'\n')
   print(json.dumps(report,indent=2))
if __name__=='__main__':main()
