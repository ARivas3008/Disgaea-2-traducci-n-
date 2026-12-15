#!/usr/bin/env python3
"""Add exact P18A layer to existing P17B FULL sources/assets, preserving DLC."""
import pathlib, json, hashlib
HERE=pathlib.Path(__file__).resolve().parent
DELTA=bytes.fromhex("1f8b08000000000002ff7331720930646064800219206602f13e30ca4285dc1ff131303103193e92a68ce9400e081c37616260620233190dc405c18c4d20bd50b12750b10deecc10f32419a7c68b8085f461566c613c0a15ca870929329a264084cc1142b998424ba142ee08a1b750217b84906e2244c81b21549988a16a2754c81a21f43511c346dd2488903342a81053682b54481d2624c978172a74d94f8581e90090a1c3b0a27f2207a7cd86502d534e062ec10f409a1d483f09d3326505d233c2b54c99813448d30b0f152e105dd30aa1c1610bc42120864303c7032131860d7d120c0c3b8219d881420250f986a940b11f973940ca58f8211859fec212a0bcc015b0bc8a3704a3e85f61c1c0100391cfe1846056a83c0300f4e6357b33020000")
BASE="5f9f9907ceca671ee4d06b6a6cff3911e06b0a85d007750faef04c97276c421c"
TARGET="a6005ff1f441455400d2fbd3ed0b277f0323ebc6851d16d070b9e7aca2a6295a"
def sha(x):return hashlib.sha256(x).hexdigest()
def main(p):
    a=p/"assets"; mf=a/"manifest.json"
    m=json.loads(mf.read_text())
    assert m["target_sha"]==BASE and len(m["stages"])==22 and len(list(a.iterdir()))==88
    legacy=json.loads((a/"dlc_manifest.json").read_text())["legacy_assets"]
    assert len(legacy)==73 and all(sha((a/k).read_bytes())==v for k,v in legacy.items())
    name="p18a_eboot.d2p.gz"
    assert not (a/name).exists()
    m["stages"].append(dict(name="P18A",sha=TARGET,rows=[dict(name="EBOOT",offset=859052032,source_bytes=3715632,target_bytes=3715696,source_sha256="4dc652fd5fe7113950592e6eef3af9df77f7997418bc85edeb62cf7491af34fd",target_sha256="de7241ea0969596c20965fe16e16f6ce2e3b4e75be4d9979e1daec32b4ae8edd",delta=name,delta_sha256=sha(DELTA),size_offset=49314,source_size_value=3715632,size_value=3715696)]))
    m["target_sha"]=TARGET
    (a/name).write_bytes(DELTA)
    mf.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")))
    win=p/"main_windows.go";win.write_text(win.read_text().replace("P17B","P18A"))
    assert len(list(a.iterdir()))==89
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("patcher",type=pathlib.Path);main(p.parse_args().patcher)
