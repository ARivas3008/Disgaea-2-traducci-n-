#!/usr/bin/env python3
"""Reproduce the two verified A08 ANM block deltas from authenticated JP START.
Not a full ISO/EDAT delta or distribution patcher; never writes game files.
"""
import argparse, json, pathlib, runpy, struct, shutil
from anm9001_fixed_graph import compose, require
HERE=pathlib.Path(__file__).resolve().parent
JP_START="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"
P19_SHA="44b7aadc49050eeb420c0345530a92be25955831285408a14dc85de9c65377fc"
P20_SHA="de3755ddfcd43705af8252f681def2f4b126720ec47fdf1657a5db47e25b20c3"
A02_SHA="6399dd8a7ac7f66a3e54567d741fa84d8176ea82c40b4fe759e89f3a368f3fad"
A08_SHA="e29bfb7fef2f15347c48b7eaa3a03f1c5c6cc3014e7a5184c593d1bfe69ccca2"
def generate(source,out):
    require(__debug__,"assertions required")
    require(not out.exists(),"output exists")
    R19=runpy.run_path(str(HERE.parent/"RC13D_P19"/"rebuild.py"))
    R20=runpy.run_path(str(HERE.parent/"RC13D_P20"/"rebuild.py"))
    R02=runpy.run_path(str(HERE/"rebuild_a02_a03.py"))
    D=runpy.run_path(str(HERE.parent/"RC13D_P20"/"extend_full.py"))
    sha=R20["sha"]
    s=source.read_bytes()
    require(len(s)==5012594 and sha(s)==JP_START,"JP START mismatch")
    y=R20["inner"](R20["decode"](s))["anm0000.dat"]
    hits=[b for _,_,b in R20["blocks"](y) if b[:2]==struct.pack("<H",9001)]
    require(len(hits)==1,"ANM missing or duplicate")
    native=hits[0]
    b19=R19["compose"](native);require(sha(b19)==P19_SHA,"P19 mismatch")
    b20=R20["compose"](b19);require(sha(b20)==P20_SHA,"P20 mismatch")
    b02=R02["compact"](b20);require(sha(b02)==A02_SHA,"A02 mismatch")
    b08=compose(native);require(len(b08)==38796 and sha(b08)==A08_SHA,"A08 mismatch")
    rows=[];assets={}
    for label,old in (("P20_DLC_ANM9001",b20),("A07_ISO_ANM9001",b02)):
        d=D["anchored_delta"](old,b08)
        require(D["check_delta"](old,d)==b08,"delta roundtrip")
        name=label+"_to_A08.d2p.gz"
        assets[name]=d
        rows.append(dict(name=name,scope="ANM 9001 only, not ISO or EDAT",source_size=len(old),source_sha256=sha(old),target_size=len(b08),target_sha256=sha(b08),delta_size=len(d),delta_sha256=sha(d)))
    # gzip bytes can vary by zlib/platform, but all input/output resource hashes are fixed.
    manifest={"version":"P21-A08 experimental","scope":"Only ANM 9001; not a cumulative ISO patch or full EDAT delta","verified_roundtrip":True,"ppsspp_verified":False,"full_iso_reconstructed":False,"deltas":rows}
    out.mkdir()
    try:
        for name,data in assets.items():
            (out/name).write_bytes(data)
            require(sha((out/name).read_bytes())==sha(data),"write verification")
        (out/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf8")
    except BaseException:
        shutil.rmtree(out);raise
    print(json.dumps(manifest,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("jp_start",type=pathlib.Path)
    p.add_argument("out",type=pathlib.Path)
    a=p.parse_args();generate(a.jp_start,a.out)
