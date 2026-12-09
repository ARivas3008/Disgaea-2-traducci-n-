#!/usr/bin/env python3
"""Build the direct RC12P texture overlay from the user's original ISO and RC12P TXP.
Usage: python build_direct_overlay.py original.iso name_ES_RC12P.txp names_rc12p.json
Use --diagnostic-prefix only for resource-level QA on incomplete authentic ISO.
No original game assets or decrypted executable are distributed by this builder.
"""
import argparse, base64, json, zlib
from pathlib import Path
from integrate import sha, hash_file, require, name_extent, read_at, M, R

def main():
    p=argparse.ArgumentParser()
    p.add_argument("iso",type=Path)
    p.add_argument("txp",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--diagnostic-prefix",action="store_true")
    a=p.parse_args()
    require(not a.out.exists(),"Output exists")
    if not a.diagnostic_prefix:
        require(a.iso.stat().st_size==854360064 and hash_file(a.iso)==M["original_iso_sha256"],"Complete authentic JP ISO required")
    with a.iso.open("rb") as f:
        off,size=name_extent(f)
        old=read_at(f,off,size)
    new=a.txp.read_bytes()
    require(size==32848 and len(new)==size,"Unexpected TXP size")
    require(sha(old)==M["texture_sha256_original"],"Original resource mismatch")
    require(sha(new)==R["target_texture_sha256"],"RC12P texture mismatch")
    d=bytes(x^y for x,y in zip(old,new))
    z=zlib.compress(d,9)
    require(bytes(x^y for x,y in zip(old,zlib.decompress(z)))==new,"Delta roundtrip failed")
    manifest={"format":"D2-NAMES-1","version":"RC12P","release_allowed":False,
        "source_sha256":sha(old),"target_sha256":sha(new),"size":size,
        "xor_zlib_base64":base64.b64encode(z).decode(),
        "renderer_start":M["renderer_start"],"renderer_end":M["renderer_end"],
        "renderer_preimage_sha256":M["renderer_preimage_sha256"],
        "renderer_target_sha256":R["target_renderer_sha256"],
        "renderer_target_hex":R["renderer_target_hex"],
        "renderer_contexts":M["checks"],"rectangles":R["rectangles"]}
    a.out.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Resource offset:",off,"compressed XOR:",len(z),"changed bytes:",sum(x!=0 for x in d))
    print("Resource-level QA only; no release authorization.")
if __name__=="__main__":main()
