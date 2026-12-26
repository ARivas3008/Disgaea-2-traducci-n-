#!/usr/bin/env python3
"""Restore the authenticated A09AI zombie description under A09AK selector logic.
Build an autonomous cumulative VCDIFF against the original JP ISO.
No game ISO, executable, artwork or other resources included.
"""
import argparse, hashlib, json, mmap, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/"a09ak"))
from build_a09ak import windows, assemble, sha, JP_SHA, ELF_ISO, START, END
PARENT_SHA="1e90e0f2f01c878a02ef8383e4abb626dab9245ec820a679515d0632aaa9e502"
PARENT_DELTA_SHA="54769483db82ed1d630f09395dc12ec4e8844a29d76e68c8e4502c3e9be8a8e4"
OLD=b"Se recupera por completo al vencer con un ataque normal."
RESTORED=b"Se recupera por completo al derrotar a un rival con ataque normal."
P=ELF_ISO+0x192170
SLOT=112
OLD_SLOT_SHA="7addddd5ab07bfe834eb5432c0c8076b2638d9f091dc982f4036396e60db8e01"
RESTORED_SLOT_SHA="25dffb18c9e8935d41f695b4535b3f7c2697838578a7e7cd20bb1997368acc2c"
def main():
 ap=argparse.ArgumentParser();ap.add_argument("jp",type=pathlib.Path);ap.add_argument("ak_delta",type=pathlib.Path);ap.add_argument("output",type=pathlib.Path);ap.add_argument("--iso",type=pathlib.Path);a=ap.parse_args()
 d=a.ak_delta.read_bytes();assert sha(d)==PARENT_DELTA_SHA
 old=OLD.ljust(SLOT,b"\0");new=RESTORED.ljust(SLOT,b"\0")
 assert len(OLD)==56 and len(RESTORED)==66 and sha(old)==OLD_SLOT_SHA and sha(new)==RESTORED_SLOT_SHA
 q=P+SLOT
 spans=[(t,n,v,s) for win in windows(d) for t,n,v,s in win if t<q and t+n>P]
 assert len(spans)==1
 t,n,v,s=spans[0];assert v is not None and t<=P<q<=t+n
 v+=P-t;assert d[v:v+SLOT]==old
 fixed=d[:v]+new+d[v+SLOT:];assert len(d)==len(fixed)
 assert list(windows(d))==list(windows(fixed))
 # Independently locate and compare the A09AK renderer block in the target.
 lo=ELF_ISO+START;hi=ELF_ISO+END
 block=[(t,n,v,s) for win in windows(fixed) for t,n,v,s in win if t<hi and t+n>lo]
 assert len(block)==1
 bt,bn,bv,bs=block[0];assert bv is not None and bt<=lo<hi<=bt+bn
 assert fixed[bv+lo-bt:bv+hi-bt]==assemble()
 h0=hashlib.sha256();h1=hashlib.sha256();modified=0;diffbytes=0;total=0
 with a.jp.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as orig:
  assert sha(orig)==JP_SHA;dest=a.iso.open("wb") if a.iso else None
  try:
   for win in windows(d):
    for t,n,o,s in win:
     before=d[o:o+n] if o is not None else orig[s:s+n]
     after=fixed[o:o+n] if o is not None else before
     if before!=after:
      assert t<=P<q<=t+n and before[:P-t]==after[:P-t] and before[q-t:]==after[q-t:]
      modified+=1;diffbytes+=sum(x!=y for x,y in zip(before[P-t:q-t],after[P-t:q-t]))
     h0.update(before);h1.update(after);total+=n
     if dest:dest.write(after)
  finally:
   if dest:dest.close()
 assert h0.hexdigest()==PARENT_SHA and modified==1
 a.output.write_bytes(fixed)
 qa=dict(version="A09AL",source_sha256=JP_SHA,parent_iso_sha256=PARENT_SHA,parent_xdelta_sha256=PARENT_DELTA_SHA,target_iso_sha256=h1.hexdigest(),xdelta_sha256=sha(fixed),xdelta_bytes=len(fixed),iso_bytes=total,scope="zombie class 2030, help record 59, third line, token 113",restored_slot_iso_offset=hex(P),original_help_bytes=56,restored_help_bytes=66,restored_slot_sha256=RESTORED_SLOT_SHA,changed_bytes=diffbytes,all_other_iso_bytes_equal=True,selector_a09ak_logic_identical=True,selector_block_sha256=sha(assemble()),runtime_selector_visual_status="pending")
 a.output.with_suffix(".qa.json").write_text(json.dumps(qa,indent=2)+"\n");print(json.dumps(qa,indent=2))
if __name__=="__main__":main()
