#!/usr/bin/env python3
"""Fix dynamic TALK insertion: count actual glyphs, normalize ASCII, respect row/source bounds.
All content and layout remain identical to A09AP. Only four redundant routines change."""
import sys,struct,hashlib,string,json, pathlib, subprocess, mmap
R=pathlib.Path(__file__).resolve().parent; W=R.parent
sys.path.insert(0,str(W))
from disk_bank import I,A,J,shift,R as REGS
from audit_charhelp import iso_files
sys.path.insert(0,str(W/'pmf_qa'))
from build_a09ap import compose, windows,sha,JP_SHA
AP='0dbf8cd440dc7cbdff8b83e8e2f7af9ffc265228b1b4ccfe241ef260b304e641'
DELTA='140219ad3adb2bd3c8292aebc15adaed7b4546fa11e597a7c48a836689872296'
NAME='Disgaea2_RC13D_P21_A09AQ_FULL_ISO_Experimental.xdelta'
BASE=0x08803fac
ENTRIES=[0x8891884,0x889191c,0x88919b4,0x8891a4c]
SLOTS=[0xd2fc,0xd31c,0xd39c,0xd3dc]
CAPS=[32,128,64,32]
END=0x8891b40
CHUNKS=[a+16 for a in ENTRIES]
TABLE=CHUNKS[3]+12
CODES={c:0x5c+i+(0x5c+i>=0x7f) for i,c in enumerate(string.printable[:95])}
def build_code():
 words={}; labels={}; fix=[]; cursor=0
 def at(a):
  nonlocal cursor;cursor=a
 def e(w):
  nonlocal cursor
  assert cursor not in words,hex(cursor);words[cursor]=w;cursor+=4
 def label(n):labels[n]=cursor
 def br(op,rs,rt,n,delay=0):
  fix.append((cursor,op,rs,rt,n));e(0);e(delay)
 def j(n,delay=0):
  fix.append((cursor,2,None,None,n));e(0);e(delay)
 for addr,slot,cap in zip(ENTRIES,SLOTS,CAPS):
  at(addr);e(I(9,'a1','s2',slot-0x7ff8));e(I(9,'a1','a1',0x7ff8));j('init',I(9,'a2','zero',cap))
 at(CHUNKS[0]);label('init')
 e(I(33,'t0','s2',0x3862));e(I(33,'t1','s2',0x3864))
 e(I(11,'t3','t0',56));br(4,'t3','zero',END,I(11,'t3','t1',3));br(4,'t3','zero',END)
 e(shift('t2','t1',3));e(A(35,'t2','t2','t1'));e(shift('t2','t2',4));e(A(33,'t2','t2','s2'));e(I(9,'t2','t2',0x3874));e(shift('t3','t0',1));e(A(33,'t2','t2','t3'))
 e(I(9,'t4','zero',55));e(A(35,'t4','t4','t0'))
 e(I(15,'t5','zero',1));e(A(33,'t5','t5','s2'));e(I(35,'t5','t5',-0x2d50))
 br(4,'t5','zero','convert',A(33,'s1','zero'))
 j('scan')
 assert cursor<=ENTRIES[0]+124,hex(cursor)
 at(CHUNKS[1]);label('scan')
 br(4,'t4','zero','finish')
 e(I(36,'t7','t5',0));br(4,'t7','zero','convert',I(9,'t5','t5',1))
 e(I(9,'t4','t4',-1));e(I(11,'t7','t7',0x80));br(5,'t7','zero','scan')
 j('scan',I(9,'t5','t5',1))
 label('convert')
 br(4,'t4','zero','finish')
 br(4,'a2','zero','finish')
 e(I(36,'t7','a1',0));br(4,'t7','zero','finish',I(9,'a1','a1',1))
 e(I(9,'a2','a2',-1));e(I(11,'t8','t7',0x80));br(5,'t8','zero','ascii')
 j('pair')
 assert cursor<=ENTRIES[1]+124,hex(cursor)
 at(CHUNKS[2]);label('pair')
 br(4,'a2','zero','finish')
 e(I(36,'t8','a1',0));br(4,'t8','zero','finish')
 e(I(9,'a1','a1',1));j('emit',I(9,'a2','a2',-1))
 label('ascii')
 e(I(9,'t8','t7',-32));e(I(11,'t9','t8',95));br(5,'t9','zero','lookup')
 e(I(9,'t8','zero',ord('?')-32))
 label('lookup')
 e(I(15,'t9','zero',TABLE>>16));e(I(13,'t9','t9',TABLE&65535));e(A(33,'t8','t8','t9'));e(I(36,'t8','t8',0));e(I(9,'t7','zero',0xf0))
 label('emit')
 e(I(40,'t7','t2',0));e(I(40,'t8','t2',1));e(I(9,'t2','t2',2));e(I(9,'t0','t0',1));e(I(9,'s1','s1',1));j('convert',I(9,'t4','t4',-1))
 assert cursor<=ENTRIES[2]+124,hex(cursor)
 at(CHUNKS[3]);label('finish')
 e(I(40,'zero','t2',0));j(END,I(41,'t0','s2',0x3862))
 assert cursor==TABLE
 for p,op,rs,rt,n in fix:
  dest=labels[n] if isinstance(n,str) else n
  words[p]=J(dest) if op==2 else I(op,rt,rs,(dest-p-4)//4)
 chunks=[]
 for start in ENTRIES:
  b=bytearray(124)
  for p,w in words.items():
   if start<=p<start+124:struct.pack_into('<I',b,p-start,w)
  if start==ENTRIES[3]:b[TABLE-start:TABLE-start+95]=bytes(CODES[chr(i)] for i in range(32,127))
  assert len(b)==124
  chunks.append((start-BASE,bytes(b)))
 return chunks
def main():
 d=(W/'out/Disgaea2_RC13D_P21_A09AP_FULL_ISO_Experimental.xdelta').read_bytes();assert sha(d)==DELTA
 with open(W/'JP.iso','rb') as jf,open(W/'A09AP.iso','rb') as af,mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ) as jp,mmap.mmap(af.fileno(),0,access=mmap.ACCESS_READ) as ap:
  assert sha(jp)==JP_SHA and sha(ap)==AP
  files=iso_files(ap);p,z=files['/PSP_GAME/SYSDIR/EBOOT.BIN'] if '/PSP_GAME/SYSDIR/EBOOT.BIN' in files else next(v for k,v in files.items() if k.endswith('/EBOOT.BIN'))
  elf=bytes(ap[p:p+z]);assert elf[:4]==b'\x7fELF'
  # Confirm no external native jump/branch targets the four replaced interiors.
  for at in range(0x54,0x160aec,4):
   va=at+BASE
   if any(a<=va<a+124 for a in ENTRIES):continue
   w=struct.unpack_from('<I',elf,at)[0];op=w>>26
   dest=None
   if op in (2,3):dest=((va+4)&0xf0000000)|((w&0x3ffffff)<<2)
   elif op in (1,4,5,6,7,20,21,22,23):dest=va+4+4*struct.unpack('<h',struct.pack('<H',w&65535))[0]
   if dest is not None and any(a<dest<a+124 for a in ENTRIES):raise AssertionError((hex(va),hex(dest)))
  c=build_code()
  changes=[(p+o,p+o+len(b),b) for o,b in c]
  out=W/'A09AQ.iso'
  with out.open('wb') as f:
   last=0
   for a,z,b in changes:f.write(ap[last:a]);f.write(b);last=z
   f.write(ap[last:])
  patch=compose(d,changes);(W/'out'/NAME).write_bytes(patch)
  with out.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as q:
   assert iso_files(q)==files;last=0;h=hashlib.sha256()
   for win in windows(patch):
    for t,n,o,s in win:
     actual=patch[o:o+n] if o is not None else jp[s:s+n]
     assert t==last and actual==q[t:t+n],(t,n)
     h.update(actual);last+=n
   assert last==len(q)==len(ap)
   last=0
   for a,z,b in changes:assert q[last:a]==ap[last:a];last=z
   assert q[last:]==ap[last:]
   qa={'version':'A09AQ','source_sha256':JP_SHA,'parent_iso_sha256':AP,'parent_delta_sha256':DELTA,'target_iso_sha256':h.hexdigest(),'xdelta_sha256':sha(patch),'xdelta_size':len(patch),'iso_size':len(q),'changed_elf_spans':[[hex(a-p),z-a] for a,z,b in changes],'all_other_bytes_identical':True,'all_pmf_identical_to_A09AP':True,'dlc_update_required':False}
   (W/'out/A09AQ_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2))
if __name__=='__main__':main()
