#!/usr/bin/env python3
import argparse,base64,hashlib,json,shutil,struct
from pathlib import Path
def hfile(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def apply_plan(src,dst,plan):
    if src.resolve()==dst.resolve() or dst.exists():raise ValueError("destination must be new")
    if src.stat().st_size!=plan["iso_bytes"] or hfile(src)!=plan["base_iso_sha256"]:raise ValueError("wrong base")
    with src.open('rb') as f:
        f.seek(plan["eboot_offset"]); original=f.read(plan["eboot_before_bytes"])
    if hashlib.sha256(original).hexdigest()!=plan["eboot_before_sha256"]:raise ValueError("wrong EBOOT")
    out=bytearray(original)
    prev=0
    for r in plan["ranges"]:
        a=r["offset"]; old=bytes.fromhex(r["before"]); new=bytes.fromhex(r["after"])
        if a<prev or len(old)!=len(new) or out[a:a+len(old)]!=old:raise ValueError("invalid range")
        out[a:a+len(old)]=new;prev=a+len(old)
    out.extend(base64.b64decode(plan["append_base64"],validate=True))
    if len(out)!=plan["eboot_after_bytes"] or hashlib.sha256(out).hexdigest()!=plan["eboot_after_sha256"]:raise ValueError("wrong target EBOOT")
    tmp=dst.with_suffix(dst.suffix+'.partial')
    if tmp.exists():raise ValueError("temporary exists")
    try:
        shutil.copyfile(src,tmp)
        with tmp.open('r+b') as f:
            f.seek(plan["eboot_size_field"])
            if f.read(8)!=struct.pack("<I",len(original))+struct.pack(">I",len(original)):raise ValueError("bad ISO size field")
            f.seek(plan["eboot_size_field"]); f.write(struct.pack("<I",len(out))+struct.pack(">I",len(out)))
            f.seek(plan["eboot_offset"]); f.write(out)
        if tmp.stat().st_size!=plan["iso_bytes"] or hfile(tmp)!=plan["target_iso_sha256"]:raise ValueError("wrong target ISO")
        tmp.rename(dst)
    except:
        tmp.unlink(missing_ok=True);raise
if __name__=="__main__":
    p=argparse.ArgumentParser(description="Internal development reproducer; requires exact P15Z ISO.")
    p.add_argument("source",type=Path);p.add_argument("destination",type=Path)
    p.add_argument("--plan",type=Path,default=Path(__file__).with_name("P16_PLAN.json"))
    a=p.parse_args();apply_plan(a.source,a.destination,json.loads(a.plan.read_text()));print(hfile(a.destination))
