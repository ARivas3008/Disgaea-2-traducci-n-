#!/usr/bin/env python3
"""Apply or reverse D2-DLC-XOR-2; validate all inputs before writing."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--patch",type=Path,default=Path(__file__).with_name("parche_dlc_visual.json"));p.add_argument("--reverse",action="store_true")
    a=p.parse_args();j=json.loads(a.patch.read_text())
    if j["format"]!="D2-DLC-XOR-2" or a.output.exists():raise ValueError("Patch or destination invalid")
    old,new=("sha256_modified","sha256_original") if a.reverse else ("sha256_original","sha256_modified")
    todo={}
    for r in j["records"]+[dict(j["pbp"],files=[j["pbp"]["name"]],offset=0)]:
        delta=zlib.decompress(base64.b64decode((r.get("xor_zlib_base64") or r["delta_zlib_base64"]),validate=True));o=r["offset"]
        for name in r["files"]:
            b=(a.source/name).read_bytes()
            if len(b)!=r["size"] or sha(b)!=r[old] or o+len(delta)>len(b):raise ValueError(name+" source mismatch")
            v=b[:o]+bytes(x^y for x,y in zip(b[o:o+len(delta)],delta))+b[o+len(delta):]
            if sha(v)!=r[new]:raise ValueError(name+" target mismatch")
            todo[name]=v
    a.output.mkdir(parents=True)
    for n,v in todo.items():(a.output/n).write_bytes(v)
    print("Verified",len(todo),"files")
if __name__=="__main__":main()
