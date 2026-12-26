#!/usr/bin/env python3
"""Verify restored A09AI slot and unchanged A09AK engine on complete ISOs."""
import argparse, csv, json, mmap, pathlib, sys
from contextlib import ExitStack
root=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root));sys.path.insert(0,str(root/"a09ak"))
import audit_creation_selector as selector
from audit_charhelp import iso_files,get
from build_a09al import *
from test_a09ak import run
def main():
 ap=argparse.ArgumentParser();ap.add_argument("jp",type=pathlib.Path);ap.add_argument("ai",type=pathlib.Path);ap.add_argument("ak",type=pathlib.Path);ap.add_argument("al",type=pathlib.Path);ap.add_argument("--json",required=True,type=pathlib.Path);a=ap.parse_args()
 with ExitStack() as s:
  jp,ai,ak,al=[s.enter_context(mmap.mmap(s.enter_context(p.open("rb")).fileno(),0,access=mmap.ACCESS_READ)) for p in (a.jp,a.ai,a.ak,a.al)]
  assert sha(jp)==JP_SHA and sha(ak)==PARENT_SHA and len(ak)==len(al)
  assert sha(ai)=="79501491fcac1e9557bbdd28f6ded93d037d26ef70b055be992cf209df7b98fa"
  assert al[P:P+SLOT]==ai[P:P+SLOT]==RESTORED.ljust(SLOT,b"\0")
  assert al[ELF_ISO+START:ELF_ISO+END]==ak[ELF_ISO+START:ELF_ISO+END]==assemble()
  for lo,hi in ((0,P),(P+SLOT,len(al))):
   for off in range(lo,hi,1<<20):
    end=min(off+(1<<20),hi);assert ak[off:end]==al[off:end]
  j,k,l=map(iso_files,(jp,ak,al));st="/PSP_GAME/USRDIR/START_JP.LZS";boot="/PSP_GAME/SYSDIR/EBOOT.BIN"
  assert get(ak,k,st)==get(al,l,st)
  jd=selector.read_members(get(jp,j,st));ld=selector.read_members(get(al,l,st))
  selector.ANCHORS=selector.ANCHORS[:2]+[(START,END,sha(assemble()))]
  prev=selector.audit_selector(jd[b"char.dat"],ld[b"char.dat"],jd[b"charhelp.dat"],ld[b"charhelp.dat"],get(ak,k,boot))
  now=selector.audit_selector(jd[b"char.dat"],ld[b"char.dat"],jd[b"charhelp.dat"],ld[b"charhelp.dat"],get(al,l,boot))
  diff=[(x,y) for x,y in zip(prev,now) if x!=y]
  assert len(diff)==1 and diff[0][0]["class_id"]==diff[0][1]["class_id"]==2030 and diff[0][1]["field"]==2
  assert diff[0][0]["actual_bytes"]==56 and diff[0][1]["actual_bytes"]==66
  lengths=[r["actual_bytes"] for r in now if r["class_id"]==2030]
  assert lengths==[56,53,66]
  # Actual restored class lengths used as conservative upper bound on glyphs.
  tests=[dict(initial_draw_nodes=n,**run(lengths,n,n*72)) for n in (20,60,100,140,180,220,300)]
  report=dict(profile="A09AL",target_iso_sha256=sha(al),exact_original_A09AI_slot=True,all_other_iso_bytes_equal=True,all_other_help_fields_unchanged=116,selector_logic_unchanged=True,zombie_three_field_lengths=lengths,total_zombie_description_bytes=sum(lengths),tests=tests,tests_passed=True,test_type="actual assembled MIPS block instruction interpreter, controlled native draw stub",native_selector_visual_status="pending")
  a.json.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2))
if __name__=="__main__":main()
