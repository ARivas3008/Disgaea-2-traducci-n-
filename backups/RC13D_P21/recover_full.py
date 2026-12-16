#!/usr/bin/env python3
"""Development recovery, JP original + historical P20 VCDIFF -> exact P21-A07.
Not a distribution patcher. Does not modify inputs or integrate P21 into DLC.
Run from a checkout of the cumulative branch; Python 3.11+, C++ and LLVM.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from p20_vcdiff import decode

JP = "afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
STAGES = [
    ("P20", "fc7d6eca345e6932ad6ff3f3172977c04994186cf67f476908156849a486a824"),
    ("A01", "4704c83effa75ccc59a41ff03b9ac8794c0ea38eb3cde0793e1990c8ae8e683b"),
    ("A02", "b529f29986b318c14274bda9c7f25bc17eb1a337f32480dc2bf5fce29063a4b7"),
    ("A03", "e70b608b42196194ae972081e707bca3c4950052af31eb2612f4f8865e531a5d"),
    ("A04", "7547b121460745b451483e1f42b71e9b48e0d1c815ae06595264564d260cc6f1"),
    ("A05", "ef15875777fb1bd072e275b56ba25a7417f7c2538b0e1df36b068cc56655f5c3"),
    ("A06", "4300a1e4e0a2f5907d5f814051be0bedc64e8ebadbedd47aaa420a579666605b"),
    ("A07", "e01cacafe1f073b6f2022284d060610ae11a661ba2d9989ed0b13bb28e64ac6b"),
]
SIZE = 862769152
HERE = Path(__file__).resolve().parent

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def check(path, size, digest):
    require(path.stat().st_size == size, f"{path}: wrong size")
    with path.open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    require(actual == digest, f"{path}: SHA-256 mismatch: {actual}")
    print(f"{path.name}: SHA-256 {actual} PASS", flush=True)

def run(args):
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    subprocess.run([str(v) for v in args], check=True, env=env)

def recover(jp, delta, output):
    check(jp, 854360064, JP)
    require(not output.exists(), "Output already exists")
    require(output.parent.is_dir(), "Output directory does not exist")
    require(delta.is_file(), "Missing historical P20 VCDIFF")
    for tool in ("c++", "clang", "ld.lld", "llvm-objcopy"):
        require(shutil.which(tool), f"Missing development dependency: {tool}")
    require(shutil.disk_usage(output.parent).free >= 3 * SIZE, "Need at least 3 ISO sizes free")
    with tempfile.TemporaryDirectory(prefix="p21_recovery_", dir=output.parent) as td:
        w = Path(td)
        compressor = w / "compress"
        run(["c++", "-O2", "-std=c++17", HERE.parent.parent / "rom_hacking/v93_s02/compress.cpp", "-o", compressor])
        previous = w / "P20.iso"
        decode(jp, delta, previous, SIZE)
        check(previous, SIZE, STAGES[0][1])
        for stage, digest in STAGES[1:]:
            target = w / (stage + ".iso")
            if stage == "A01":
                args = [HERE / "rebuild_a01_d01.py", stage, previous, target, compressor]
            elif stage in ("A02", "A03"):
                args = [HERE / "rebuild_a02_a03.py", stage, previous, target, compressor]
            else:
                args = [HERE / ("rebuild_" + stage.lower() + ".py"), previous, target]
            run([sys.executable, *args])
            check(target, SIZE, digest)
            previous.unlink()
            previous = target
        # Same filesystem; do not overwrite an existing path.
        os.link(previous, output)
    print("A07 exact binary recovered; no PPSSPP/DLC certification.", flush=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("jp", type=Path)
    p.add_argument("p20_xdelta", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    recover(a.jp.resolve(), a.p20_xdelta.resolve(), a.output.absolute())

if __name__ == "__main__":
    main()
