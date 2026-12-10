#!/usr/bin/env python3
"""Restore the exact RC13C patcher backup after both archives are uploaded."""
import hashlib, json, pathlib, sys, zipfile
root = pathlib.Path(__file__).resolve().parent
m = json.loads((root / "MANIFEST.json").read_text(encoding="utf8"))
dest = pathlib.Path(sys.argv[1])
if dest.exists():
    raise SystemExit("Choose a new destination")
allfiles = {}
for p in m["packages"]:
    f = root / p["name"]
    b = f.read_bytes()
    if len(b) != p["bytes"] or hashlib.sha256(b).hexdigest() != p["sha256"]:
        raise SystemExit("Archive mismatch: " + f.name)
    with zipfile.ZipFile(f) as z:
        infos = z.infolist()
        if len(infos) != p["members"] or z.testzip() is not None:
            raise SystemExit("Archive inventory/CRC mismatch")
        for i in infos:
            path = pathlib.PurePosixPath(i.filename)
            if i.is_dir() or path.is_absolute() or ".." in path.parts or "\\" in i.filename or ":" in i.filename or i.filename in allfiles:
                raise SystemExit("Unsafe/duplicate entry: " + i.filename)
            allfiles[i.filename] = z.read(i)
for e in m["binaries"]:
    b = allfiles[e["path"]]
    if len(b) != e["bytes"] or hashlib.sha256(b).hexdigest() != e["sha256"]:
        raise SystemExit("Delta mismatch: " + e["path"])
dest.mkdir(parents=True)
for name, b in allfiles.items():
    p = dest / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b)
print("Verified", len(m["binaries"]), "binary deltas/plans;", len(allfiles), "files restored.")
