#!/usr/bin/env python3
"""Reproduce V92-P03 candidate on a local original SCRIPTPACK.DAT or JP ISO.
Only the specified 69-byte range changes. Not a complete patch or runtime-certified."""
import argparse, hashlib, json, shutil, struct, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"rom_hacking/v92_p01"))
sys.path.insert(0,str(ROOT/"rom_hacking/start_jp"))
from compile_master import Codec, read_pinned, FONT, FONT_SHA
import start_jp_tool as st
def req(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def make_pages(pages,codec,final=3):
    # Candidate syntax only: no voice or actor commands are generated.
    req(pages and final in (2,3),"Unsupported page layout")
    out=bytearray()
    for i,lines in enumerate(pages):
        req(1<=len(lines)<=3,"Line limit (conservative prototype)")
        for line in lines:
            x=codec.encode(line)
            req(x and b"\0" not in x and b"\n" not in x,"Invalid native line")
            req(codec.decode(x)==line,"Codec roundtrip")
            out.extend(b"\x01"+x+b"\0")
        out.append(2 if i<len(pages)-1 else final)
    return bytes(out)
def apply(pack,q,codec):
    req(sha(pack)==q["old_pack_sha256"],"Wrong original SCRIPTPACK")
    rows=st.entries(pack)
    _,p,n,_=rows[q["resource"]]
    req((p,n)==(q["talk_pack_offset"],q["talk_size"]),"Talk directory mismatch")
    talk=pack[p:p+n]
    req(sha(talk)==q["old_talk_sha256"],"Talk hash mismatch")
    o=q["offset"];old=bytes.fromhex(q["old_hex"])
    new=make_pages(q["pages"],codec)
    req(new.hex()==q["new_hex"] and len(old)==len(new)==q["span_bytes"],"Patch mismatch")
    req(talk[o:o+len(old)]==old and old[-1]==new[-1]==3,"Original span mismatch")
    t=talk[:o]+new+talk[o+len(old):]
    req(sha(t)==q["new_talk_sha256"],"Output talk mismatch")
    out=pack[:p]+t+pack[p+n:]
    req(len(out)==len(pack) and sha(out)==q["new_pack_sha256"],"Output pack mismatch")
    req(st.entries(out)==rows,"Directory changed")
    req(all(pack[a:a+b]==out[a:a+b] for k,(_,a,b,_) in rows.items() if k!=q["resource"]),"Sibling changed")
    return out
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=Path);ap.add_argument("output",type=Path)
    ap.add_argument("--iso",action="store_true",help="Source and output are ISO copies; only SCRIPTPACK bytes patched")
    a=ap.parse_args()
    req(not a.output.exists() and a.source.resolve()!=a.output.resolve(),"Output must be new")
    q=json.loads(Path(__file__).with_name("QA_PROBE.json").read_text(encoding="utf8"))
    codec=Codec(read_pinned(FONT,FONT_SHA))
    if a.iso:
        with a.source.open("rb") as f:
            f.seek(q["pack_iso_offset"]);pack=f.read(q["pack_size"])
        result=apply(pack,q,codec)
        # Same size, one changed byte range, no ISO directory edits.
        shutil.copyfile(a.source,a.output)
        with a.output.open("r+b") as f:
            f.seek(q["absolute_iso_offset"])
            f.write(bytes.fromhex(q["new_hex"]))
            f.seek(q["pack_iso_offset"])
            req(f.read(q["pack_size"])==result,"ISO reread mismatch")
    else:a.output.write_bytes(apply(a.source.read_bytes(),q,codec))
    print("Static probe generated; font must be integrated independently. No runtime certification.")
if __name__=="__main__":main()
