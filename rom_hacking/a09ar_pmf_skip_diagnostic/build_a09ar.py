#!/usr/bin/env python3
"""A09AR diagnostic only: disable button-initiated skip for MOV01-07, not MOV00.
No PMF, DLC, or dialogue changes. Cumulative from verified Japanese source."""
import sys,struct,hashlib,json,pathlib,mmap
W=pathlib.Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W),str(W/'pmf_qa')]
from disk_bank import I,A,J
from audit_charhelp import iso_files
from build_a09ap import compose, windows, sha, JP_SHA
BASE=0x08803fac; START=0x8846e1c
AQ='15937f5d4bd72444b9b2f2849923f7a2fb5410025533ec8f0201dd147d5861db'
DELTA='c4f5d1156272ca5e58b2b8762ce88a5c8e4c9fbfc2f74c152591496c1d1a3400'
NAME='Disgaea2_RC13D_P21_A09AR_DIAGNOSTICO_SALTO_ANUNCIOS.xdelta'
OLD=struct.pack('<9I',0x52000005,0x00002021,0x0e211bb4,0x24040001,0x10000004,0x27a30110,0x0e211bb4,0,0x27a30110)
# a0=(index == 0) AND (original caller allowed skipping).
# Use unchanged initialization function. No new allocation or code cave.
NEW=struct.pack('<9I',I(15,'v0','zero',0x08d4),I(35,'v0','v0',-0x2ed0),I(11,'a0','v0',1),A(36,'a0','a0','s0'),J(0x8846ed0,3),0,0,0,I(9,'v1','sp',0x110))
def main():
 d=(W/'out/Disgaea2_RC13D_P21_A09AQ_FULL_ISO_Experimental.xdelta').read_bytes()
 assert sha(d)==DELTA
 with open(W/'JP.iso','rb') as j,open(W/'A09AQ.iso','rb') as a,mmap.mmap(j.fileno(),0,access=mmap.ACCESS_READ) as jp,mmap.mmap(a.fileno(),0,access=mmap.ACCESS_READ) as aq:
  assert sha(jp)==JP_SHA and sha(aq)==AQ
  files=iso_files(aq);p,z=next(v for k,v in files.items() if k.endswith('/EBOOT.BIN'))
  elf=aq[p:p+z];offset=START-BASE;assert elf[offset:offset+len(OLD)]==OLD
  for at in range(0x54,0x160aec,4):
   va=at+BASE
   if START<=va<START+len(OLD):continue
   w=struct.unpack_from('<I',elf,at)[0];op=w>>26;dest=None
   if op in (2,3):dest=((va+4)&0xf0000000)|((w&0x3ffffff)<<2)
   elif op in (1,4,5,6,7,20,21,22,23):dest=va+4+4*struct.unpack('<h',struct.pack('<H',w&65535))[0]
   assert dest is None or not START<dest<START+len(OLD),(hex(va),hex(dest))
  lo=p+offset;hi=lo+len(NEW)
  out=W/'A09AR.iso'
  with out.open('wb') as f:f.write(aq[:lo]);f.write(NEW);f.write(aq[hi:])
  patch=compose(d,[(lo,hi,NEW)]);(W/'out'/NAME).write_bytes(patch)
  with out.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as ar:
   assert iso_files(ar)==files and ar[:lo]==aq[:lo] and ar[hi:]==aq[hi:]
   end=0;h=hashlib.sha256()
   for win in windows(patch):
    for t,n,o,s in win:
     actual=patch[o:o+n] if o is not None else jp[s:s+n]
     assert t==end and actual==ar[t:t+n],(t,n)
     h.update(actual);end+=n
   assert end==len(ar)==len(aq)
   result={'version':'A09AR','status':'diagnostic only','source_sha256':JP_SHA,'parent_iso_sha256':AQ,'parent_delta_sha256':DELTA,'target_iso_sha256':h.hexdigest(),'xdelta_sha256':sha(patch),'xdelta_size':len(patch),'iso_size':len(ar),'changed_elf_span':[hex(offset),len(NEW)],'actual_differing_bytes':sum(x!=y for x,y in zip(OLD,NEW)),'all_other_bytes_identical':True,'all_pmf_identical_to_A09AQ':True,'dlc_update_required':False,'intentional_skip_ads_disabled':True,'intro_skip_unchanged':True}
   (W/'out/A09AR_QA.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
