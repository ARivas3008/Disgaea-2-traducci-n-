#!/usr/bin/env python3
"""Recover exact historical build inputs from the user's own P14 EXE or ZIP.

Developer tool; does not modify a game ISO or distribute proprietary resources.
"""
import argparse
import hashlib
import json
import re
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

P14_EXE = (28184064, "d753eeab8c1c5d267b8999f61e93079fd5a771c9cdf2b049c20da22626d60295")
P14_ZIP = (35502499, "3765f753bac5cfe936adea4f5fe83bc3c12a254cbb9f8f5e3b1dd0ee901332c8")
MAGIC = b"\x1f\x8b\x08"
KEYS = ("base", "dlc", "font_base", "font_dlc", "param_pbp_sha256")

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def valid(b, item):
    return len(b) == item["bytes"] and sha(b) == item["sha256"]

def extract_exe(data, items):
    offsets = [m.start() for m in re.finditer(re.escape(MAGIC), data)]
    found = {}
    # Known compressed lengths, not arbitrary decompression. SHA fixes exact bytes.
    for item in items:
        name, n = item["path"], item["bytes"]
        hits = [p for p in offsets if p+n <= len(data)
                and hashlib.sha256(memoryview(data)[p:p+n]).hexdigest() == item["sha256"]]
        require(hits, "missing embedded payload: "+name)
        # Multiple identical copies are harmless: content hash is authoritative.
        found[name] = data[hits[0]:hits[0]+n]
    return found

def extract_zip(data, items):
    import io
    found = {}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for item in items:
            name = item["path"]
            entries = [e for e in z.infolist() if not e.is_dir()
                       and PurePosixPath(e.filename.replace("\\","/")).name == PurePosixPath(name).name
                       and e.file_size == item["bytes"]]
            hits = [z.read(e) for e in entries]
            hits = [v for v in hits if valid(v, item)]
            require(hits, "missing backup payload: "+name)
            found[name] = hits[0]
    return found

def check_manifest(expected, items):
    names = {i["path"] for i in items}
    require(len(items)==14 and len(names)==14, "historical inventory must contain 14 unique entries")
    require(all(type(i["bytes"]) is int and 0 < i["bytes"] < 10_000_000
                and re.fullmatch(r"[0-9a-f]{64}",i["sha256"]) for i in items),"inventory pins")
    assets = { "assets/"+v["delta"] for v in
              [expected["base"],expected["font_base"],*expected["dlc"],*expected["font_dlc"]] }
    require(len(assets)==12 and names==assets|{"menus/bank14_plan.json.gz","menus/system13_plan.json.gz"},
            "manifest and inventory disagree")

def same_manifest(a,b):
    return isinstance(a,dict) and all(k in a and k in b and a[k]==b[k] for k in KEYS)

def verify_embedded_manifest(data, expected, kind):
    # Search the compact or indented JSON object by its first version key.
    if kind=="exe":
        candidates=[]
        for m in re.finditer(rb'\{\s*"version"\s*:',data):
            s=data[m.start():m.start()+32768].decode("utf-8",errors="replace")
            try: obj,end=json.JSONDecoder().raw_decode(s)
            except ValueError: continue
            if same_manifest(obj,expected):
                candidates.append(s[:end].encode("utf-8"))
    else:
        import io
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            candidates=[]
            for e in z.infolist():
                if (e.is_dir() or e.file_size>32768 or
                    PurePosixPath(e.filename.replace("\\","/")).name!="manifest.json"):
                    continue
                raw=z.read(e)
                try: obj=json.loads(raw)
                except (ValueError,UnicodeDecodeError):continue
                if same_manifest(obj,expected):candidates.append(raw)
    require(candidates, "authentic embedded installer manifest not located")
    return candidates[0]

def recover(data, kind, items, expected):
    check_manifest(expected,items)
    out=extract_exe(data,items) if kind=="exe" else extract_zip(data,items)
    out["assets/manifest.json"]=verify_embedded_manifest(data,expected,kind)
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("repo",type=Path)
    p.add_argument("output",type=Path,help="new directory containing recovered build resources only")
    a=p.parse_args()
    kind="exe" if a.input.suffix.lower()==".exe" else "zip" if a.input.suffix.lower()==".zip" else None
    require(kind is not None,"expected P14 EXE or ZIP")
    pin=P14_EXE if kind=="exe" else P14_ZIP
    require(a.input.stat().st_size==pin[0],"P14 input size")
    data=a.input.read_bytes()
    require(sha(data)==pin[1],"P14 input SHA-256")
    items=json.loads((a.repo/"backups/RC13C/MANIFEST.json").read_text())["binaries"]
    expected=json.loads((a.repo/"patcher/rc12t/manifest_expected.json").read_text())
    out=recover(data,kind,items,expected)
    require(not a.output.exists(),"output already exists")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.output.parent) as temp:
        root=Path(temp)/"recovered"
        root.mkdir()
        for name,b in out.items():
            target=root/name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(b)
        report={"source_sha256":sha(data),"source_kind":kind,
                "files":[{"path":k,"bytes":len(v),"sha256":sha(v)} for k,v in sorted(out.items())],
                "historical_payloads":14,"runtime_certified":False}
        (root/"RECOVERY_REPORT.json").write_text(json.dumps(report,indent=2)+"\n")
        # Create exclusive output marker before publishing files.
        a.output.mkdir(exist_ok=False)
        try:
            import shutil
            shutil.copytree(root,a.output,dirs_exist_ok=True)
        except BaseException:
            shutil.rmtree(a.output)
            raise
    print("14 exact historical payloads and matching installer manifest recovered. No ISO modified.")

if __name__=="__main__":
    main()
