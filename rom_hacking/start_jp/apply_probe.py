#!/usr/bin/env python3
"""Apply the exact tested probe delta to original JP EDAT files."""
import argparse, json
from pathlib import Path
from start_jp_tool import get, sha, replace_start, put, decode, assets, require
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("source",type=Path);p.add_argument("output",type=Path)
a=p.parse_args()
require(a.source.resolve()!=a.output.resolve(),"Use separate output directory")
d=json.loads(Path(__file__).with_name("probe_delta.json").read_text())
paths=sorted(a.source.glob("DL_JP_*.EDAT"));require(paths,"No DLC files")
outputs=[]
for path in paths:
    ed=path.read_bytes();old=get(ed);h=sha(old);require(h in d,f"Unknown original {path.name}")
    v=d[h];require(path.name in v["files"],"Unexpected variant/filename")
    o=v["offset"];b=bytes.fromhex(v["before_hex"]);n=bytes.fromhex(v["after_hex"])
    require(old[o:o+len(b)]==b,"Original bytes mismatch")
    patched=bytearray(old[:o]+n+old[o+len(b):]);put(patched,8,len(patched)-4)
    require(sha(patched)==v["output_sha256"],"Patched hash mismatch")
    before=assets(decode(old));after=assets(decode(patched))
    require([k for k in before if before[k]!=after[k]]==["HABIT.dat"],"Unexpected assets changed")
    outputs.append((path.name,replace_start(ed,bytes(patched))))
a.output.mkdir(parents=True,exist_ok=True)
for name,data in outputs:(a.output/name).write_bytes(data)
print(f"{len(outputs)} DLC patched and verified. Probe only; not final translation.")
