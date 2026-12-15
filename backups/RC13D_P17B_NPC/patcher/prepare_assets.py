#!/usr/bin/env python3
"""Regenerate embedded patch payload from authentic P15Z and exact verified ISOs."""
import argparse, gzip, hashlib, json, mmap, pathlib, runpy, shutil, struct, tempfile
P15Z="420edf5e21d20fd80088eb46d8250eda093738e9fa0e35ef99749262c2b8ff4f"
P17B="5f9f9907ceca671ee4d06b6a6cff3911e06b0a85d007750faef04c97276c421c"
def sha(x):return hashlib.sha256(x).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def make(exe,base,target):
    if fsha(base)!=P15Z or fsha(target)!=P17B:raise ValueError("ISO hash mismatch")
    recover=runpy.run_path(str(pathlib.Path(__file__).resolve().parents[2]/"RC13D_P15Z"/"recover_from_exe.py"))
    dest=pathlib.Path(__file__).resolve().parent/"assets"
    if dest.exists():raise ValueError("assets already exists")
    with tempfile.TemporaryDirectory() as td:
        src=pathlib.Path(td)/"recovered"
        m,_=recover["extract"](exe,src)
        dest.mkdir()
        try:
            stages=[]
            for k,v in m.items():
                if isinstance(v,list):
                    stages.append({"name":k,"sha":m.get(k+"_sha256",m["baseline_sha256"]),"rows":v})
                    for r in v:shutil.copyfile(src/r["delta"],dest/r["delta"])
            shutil.copyfile(src/"base.d2p.gz",dest/"base.d2p.gz")
            runs=[]
            with base.open("rb") as f,target.open("rb") as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as b:
                start=None
                for o in range(0,len(b),2048):
                    changed=a[o:o+2048]!=b[o:o+2048]
                    if changed and start is None:start=o
                    if not changed and start is not None:runs.append((start,o));start=None
                if start is not None:runs.append((start,len(b)))
                rows=[]
                for i,(lo,hi) in enumerate(runs):
                    old=a[lo:hi];new=b[lo:hi]
                    data=gzip.compress(b"D2DP1\0"+b"\x02"+struct.pack("<I",len(new))+new+b"\0",mtime=0)
                    name=f"final_{i:03}.d2p.gz";(dest/name).write_bytes(data)
                    rows.append(dict(name=name,offset=lo,source_bytes=len(old),target_bytes=len(new),source_sha256=sha(old),target_sha256=sha(new),delta=name,delta_sha256=sha(data)))
            if len(rows)!=13:raise ValueError("final range count")
            stages.append({"name":"P16–P17B","sha":P17B,"rows":rows})
            manifest={"original":m["original"],"base_delta_sha":fsha(dest/"base.d2p.gz"),"stages":stages,"target_size":target.stat().st_size,"target_sha":P17B}
            (dest/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
            print("Manifest SHA-256:",fsha(dest/"manifest.json"))
            print("Note: gzip bytes may vary by Python/zlib version; verified ISO output must be identical.")
        except BaseException:
            shutil.rmtree(dest);raise
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("exe_p15z","iso_p15z","iso_p17b"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args();make(a.exe_p15z,a.iso_p15z,a.iso_p17b)
