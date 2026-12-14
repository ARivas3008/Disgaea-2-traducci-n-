#!/usr/bin/env python3
"""Extract the 31 exact P14 embedded build inputs from the user's verified EXE."""
import argparse, hashlib, json
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("exe",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    idx=json.loads(Path(__file__).with_name("RECOVERY_INDEX.json").read_text())
    raw=a.exe.read_bytes()
    if len(raw)!=idx["source_exe_bytes"] or hashlib.sha256(raw).hexdigest()!=idx["source_exe_sha256"]:
        raise ValueError("Incorrect P14 executable")
    if a.output.exists():
        raise ValueError("Output directory must not exist")
    pending={}
    for item in idx["files"]:
        name=Path(item["path"])
        if name.is_absolute() or ".." in name.parts or name in pending:
            raise ValueError("Unsafe or duplicate path")
        start=item["offset"]; n=item["bytes"]
        data=raw[start:start+n]
        if len(data)!=n or hashlib.sha256(data).hexdigest()!=item["sha256"]:
            raise ValueError("SHA256 mismatch: "+str(name))
        blob=hashlib.sha1(b"blob "+str(n).encode()+b"\0"+data).hexdigest()
        if blob!=item["git_blob"]: raise ValueError("Git blob mismatch: "+str(name))
        pending[name]=data
    if len(pending)!=31: raise ValueError("Incomplete inventory")
    a.output.mkdir()
    for name,data in pending.items():
        target=a.output/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    print("31/31 verified inputs extracted")
if __name__=="__main__": main()
