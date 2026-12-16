#!/usr/bin/env python3
"""Development recovery from authentic P15Z EXE + full Japanese original ISO.
Reuses historical scripts and exact hashes through P20; no distribution EXE.
Requires original full ISO, Python, C++, clang, lld and llvm-objcopy.
"""
import argparse, os, pathlib, runpy, shutil, sys, tempfile
from recover_full import JP, SIZE, STAGES, check, run, require, HERE
BACKUPS=HERE.parent
CHAIN=[
("P16","RC13D_P16/apply_plan.py",862767104,"7b11f5fa4003f58b8e5234f290e05df528b24388a1340aeaee81f8d2320cf020"),
("P16A","RC13D_P16A/rebuild.py",862767104,"01bb78cbcd8ffdab5a0832f507f2056c5d0b0c53e14ac24ef4f70a2be87d3642"),
("P17","RC13D_P17_NPC/rebuild.py",SIZE,"dc41df8340b716922cbdd71abe4532fe17c4e98c9bce6fdd53b6b6429a4f4c0d"),
("P17A","RC13D_P17A_NPC/rebuild.py",SIZE,"3e0e53530f3846b03f1e0106aa4a1c8ac69dd5a36a2f84cb72b15dc438835486"),
("P17B","RC13D_P17B_NPC/rebuild.py",SIZE,"5f9f9907ceca671ee4d06b6a6cff3911e06b0a85d007750faef04c97276c421c"),
("P18A","RC13D_P18A/rebuild.py",SIZE,"a6005ff1f441455400d2fbd3ed0b277f0323ebc6851d16d070b9e7aca2a6295a"),
("P19","RC13D_P19/rebuild.py",SIZE,"1b4082883438c53c23304bc3a4873eb3827783ee413cccfedca4d1f06a808d43"),
("P20","RC13D_P20/rebuild.py",SIZE,STAGES[0][1]),
]
def recover(exe,jp,out):
    require(__debug__,"assertions required")
    check(exe,31251456,"3274c1566e66d9281c80a52c0dd3d8f68e9674d216457fe4cbf44f63a1d41411")
    check(jp,854360064,JP)
    require(not out.exists() and out.parent.is_dir(),"new output required")
    for tool in ("c++","clang","ld.lld","llvm-objcopy"):
        require(shutil.which(tool),f"missing {tool}")
    require(shutil.disk_usage(out.parent).free>=3*SIZE,"insufficient workspace")
    with tempfile.TemporaryDirectory(prefix="recover_p15z_",dir=out.parent) as td:
        w=pathlib.Path(td)
        previous=w/"P15Z.iso"
        run([sys.executable,BACKUPS/"RC13D_P15Z/recover_from_exe.py",exe,jp,previous,w/"assets"])
        check(previous,862767104,"420edf5e21d20fd80088eb46d8250eda093738e9fa0e35ef99749262c2b8ff4f")
        comp=w/"compress"
        run(["c++","-O2","-std=c++17",BACKUPS.parent/"rom_hacking/v93_s02/compress.cpp","-o",comp])
        for name,script,size,h in CHAIN:
            target=w/(name+".iso")
            args=[sys.executable,BACKUPS/script,previous,target]
            if name in ("P19","P20"):args.append(comp)
            run(args)
            check(target,size,h)
            previous.unlink();previous=target
        os.link(previous,out)
    print("Exact P20 recovered; P21, DLC and visual QA are separate.")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("exe_p15z","jp_iso","out"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args();recover(*(getattr(a,k).resolve() for k in ("exe_p15z","jp_iso","out")))
