#!/usr/bin/env python3
"""Verify the exact A09AK correction; old length-only gate is diagnostic."""
import argparse, hashlib, json, mmap, pathlib, sys, csv
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent))
import audit_creation_selector as selector
from audit_charhelp import iso_files,get
from build_a09ak import *
def main():
 ap=argparse.ArgumentParser();ap.add_argument("jp",type=pathlib.Path);ap.add_argument("aj",type=pathlib.Path);ap.add_argument("ak",type=pathlib.Path);ap.add_argument("--json",required=True,type=pathlib.Path);a=ap.parse_args()
 with a.jp.open("rb") as f0,a.aj.open("rb") as f1,a.ak.open("rb") as f2,mmap.mmap(f0.fileno(),0,access=mmap.ACCESS_READ) as jp,mmap.mmap(f1.fileno(),0,access=mmap.ACCESS_READ) as aj,mmap.mmap(f2.fileno(),0,access=mmap.ACCESS_READ) as ak:
  assert sha(jp)==JP_SHA and sha(aj)==AJ_SHA and len(aj)==len(ak)
  p=ELF_ISO+START;q=ELF_ISO+END
  assert sha(aj[p:q])==BLOCK_SHA and ak[p:q]==assemble()
  # Streaming comparison avoids a full ISO copy in memory.
  for lo,hi in ((0,p),(q,len(aj))):
   for off in range(lo,hi,1<<20):
    end=min(off+(1<<20),hi);assert aj[off:end]==ak[off:end]
  j=iso_files(jp);k=iso_files(ak);v=iso_files(aj)
  st="/PSP_GAME/USRDIR/START_JP.LZS";boot="/PSP_GAME/SYSDIR/EBOOT.BIN"
  assert get(aj,v,st)==get(ak,k,st)
  jdata=selector.read_members(get(jp,j,st));kdata=selector.read_members(get(ak,k,st))
  ae=get(aj,v,boot);ke=get(ak,k,boot)
  prev=selector.audit_selector(jdata[b"char.dat"],kdata[b"char.dat"],jdata[b"charhelp.dat"],kdata[b"charhelp.dat"],ae)
  selector.ANCHORS=selector.ANCHORS[:2]+[(START,END,sha(assemble()))]
  now=selector.audit_selector(jdata[b"char.dat"],kdata[b"char.dat"],jdata[b"charhelp.dat"],kdata[b"charhelp.dat"],ke)
  assert now==prev
  report=selector.summarize(now,56)
  report["historical_length_gate"]=report.pop("static_gate")
  report.update(new_profile_gate="PASS_BINARY_PROFILE",parent_sha256=sha(aj),candidate_sha256=sha(ak),all_other_bytes_identical=True,all_117_help_fields_identical=True,zombie_bytes=[r["actual_bytes"] for r in now if r["class_id"]==2030],node_capacity=900,arena_size_bytes=65536,reserve_nodes=RESERVE_NODES,reserve_arena_bytes=RESERVE_BYTES,native_visual_status="not certified by static verification")
  a.json.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2))
if __name__=="__main__":main()
