#!/usr/bin/env python3
"""Verify ANM reference bounds and apply/reverse an isolated member delta."""
import argparse, base64, csv, hashlib, json, struct, zlib
from pathlib import Path

def sha(b):
    return hashlib.sha256(b).hexdigest()

def apply(data, d, reverse=False):
    first, last = ("target", "source") if reverse else ("source", "target")
    if len(data) != d["size"] or sha(data) != d[first+"_sha256"]:
        raise ValueError("member hash mismatch; do not stack unknown patches")
    o, n = d["plane_offset"], d["plane_size"]
    if not 0 <= o <= o+n <= len(data):
        raise ValueError("plane bounds")
    old = data[o:o+n]
    delta = zlib.decompress(base64.b64decode(d["xor_zlib_base64"], validate=True))
    if len(delta) != n or sha(old) != d["plane_"+first+"_sha256"]:
        raise ValueError("plane mismatch")
    new = bytes(a^b for a,b in zip(old,delta))
    out = data[:o]+new+data[o+n:]
    if sha(new) != d["plane_"+last+"_sha256"] or sha(out) != d[last+"_sha256"]:
        raise ValueError("output mismatch")
    return out

def refs(b):
    h = struct.unpack_from("<10H",b)
    o = struct.unpack_from("<10I",b,20)
    sections = {}
    for s, fmt, count in [(0,"<4H",h[1]),(1,"<6H",h[2]),(2,"<6H",h[3]),(5,"<8H",h[6]),(6,"<8H",h[7])]:
        z = b[o[s]:o[s+1]]
        if len(z) != struct.calcsize(fmt)*count:
            raise ValueError("section size")
        sections[s] = list(struct.iter_unpack(fmt,z))
    a,f,p,r,t = (sections[s] for s in (0,1,2,5,6))
    checks = [
        all(x[0] < h[2] for x in a),
        all(x[0] <= y[0] for x,y in zip(a,a[1:])),
        all(x[0]==65535 or x[0]+x[1]<=h[3] for x in f),
        all(x[2]==65535 or x[2]<h[2] for x in f),
        all(x[3]==65535 or x[3]<h[2] for x in f),
        all(x[0]<len(r) for x in p),
        all(x[1]<len(t) for x in p),
    ]
    if not all(checks):
        raise ValueError("reference bounds")
    return [len(a),len(f),len(p),len(r),len(t)]

def audit(iso, output):
    from extraer_atlas import resources, blocks
    with iso.open("rb") as f, output.open("w",encoding="utf-8",newline="") as g:
        w = csv.writer(g,delimiter="\t",lineterminator="\n")
        w.writerow(["pack","index","member","block","offset","section0","section1","composition","rectangles","transforms","status"])
        for pack,j,name,y in resources(f):
            for k,p,b in blocks(y):
                w.writerow([pack,j,name,k,p,*refs(b),"OK"])

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd",required=True)
    a = sub.add_parser("audit")
    a.add_argument("iso",type=Path)
    a.add_argument("output",type=Path)
    a = sub.add_parser("apply")
    a.add_argument("member",type=Path)
    a.add_argument("delta",type=Path)
    a.add_argument("output",type=Path)
    a.add_argument("--reverse",action="store_true")
    args = p.parse_args()
    if args.cmd == "audit":
        audit(args.iso,args.output)
    else:
        if args.output.exists() or args.output.resolve()==args.member.resolve():
            raise ValueError("output must be new")
        args.output.write_bytes(apply(args.member.read_bytes(),json.loads(args.delta.read_text(encoding="utf-8")),args.reverse))
