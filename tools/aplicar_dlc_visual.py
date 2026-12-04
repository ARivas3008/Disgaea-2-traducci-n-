#!/usr/bin/env python3
"""Apply or reverse native visual DLC patch. No overwrite, no game assets included."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def transform(b,r,delta,reverse=False,offset=0):
    old,new=("sha256_modified","sha256_original") if reverse else ("sha256_original","sha256_modified")
    if len(b)!=r["size"] or sha(b)!=r[old]:raise ValueError("Input hash mismatch")
    seg=b[offset:offset+len(delta)]
    if len(seg)!=len(delta):raise ValueError("Invalid delta")
    v=b[:offset]+bytes(x^y for x,y in zip(seg,delta))+b[offset+len(delta):]
    if sha(v)!=r[new]:raise ValueError("Output hash mismatch")
    return v
def main():
    p=argparse.ArgumentParser();p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--patch",type=Path,default=Path(__file__).with_name("parche_dlc_visual.json"));p.add_argument("--reverse",action="store_true")
    a=p.parse_args();j=json.loads(a.patch.read_text())
    if j["format"]!="D2-DLC-XOR-1" or a.output.exists():raise ValueError("Patch format or output exists")
    delta=zlib.decompress(base64.b64decode(j["delta_zlib_base64"],validate=True))
    todo={}
    for r in j["records"]:
        for name in r["files"]:
            path=a.source/name
            if path.exists():todo[name]=transform(path.read_bytes(),r,delta,a.reverse,r["offset"])
    r=j.get("pbp")
    if r and (a.source/r["name"]).exists():
        todo[r["name"]]=transform((a.source/r["name"]).read_bytes(),r,zlib.decompress(base64.b64decode(r["delta_zlib_base64"],validate=True)),a.reverse)
    if not todo:raise ValueError("No matching JP DLC files found")
    a.output.mkdir(parents=True)
    for name,b in todo.items():(a.output/name).write_bytes(b)
    print("Verified files:",len(todo))
if __name__=="__main__":main()
