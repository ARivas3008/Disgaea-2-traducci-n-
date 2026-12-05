#!/usr/bin/env python3
"""Fail-closed scope recovery; no game writes. Python 3.10+."""
import argparse, hashlib, json, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PIN="d53c392bfab84b84e68313af6ffe357de5debe7d"
ZIP="198618fd1665f2dad0eb15ebcb47ea47ec7d65c4b79952b2cde66e38dc5f4c41"
def require(ok,msg):
    if not ok: raise ValueError(msg)
def key(e):
    return tuple(str(e[k]) for k in ("section","resource","record","event","offset"))
def recover(archive, accepted_member, rejected_member):
    b=(ROOT/"rom_hacking/v92_c05/EDITORIAL_CANDIDATES.json").read_bytes()
    require(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==PIN,"Candidate blob mismatch")
    pool={key(e) for e in json.loads(b)["entries"] if e["assessment"]=="candidate"}
    require(len(pool)==274,"Unexpected candidate count")
    require(hashlib.sha256(archive.read_bytes()).hexdigest()==ZIP,"C05 archive mismatch")
    with zipfile.ZipFile(archive) as z:
        def read(name):
            j=json.loads(z.read(name))
            rows=j if isinstance(j,list) else j["entries"]
            k=[key(e) for e in rows]
            require(len(set(k))==len(k),"Duplicate keys")
            return set(k)
        ok,bad=read(accepted_member),read(rejected_member)
    require(len(ok)==81 and len(bad)==49 and not ok&bad and ok|bad<=pool,"C05 ledger mismatch")
    pending=pool-ok
    require(len(pending)==193 and len(pending-bad)==144,"C06 scope mismatch")
    return {"accepted_c05":sorted(ok),"rejected_c05":sorted(bad),"untouched_c05":sorted(pending-bad),"assigned_c06":sorted(pending)}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path);p.add_argument("accepted_member");p.add_argument("rejected_member")
    a=p.parse_args()
    print(json.dumps(recover(a.archive,a.accepted_member,a.rejected_member),indent=2))
