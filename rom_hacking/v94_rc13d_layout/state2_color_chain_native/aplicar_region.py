#!/usr/bin/env python3
"""Apply only the approved-manual PNG's color-chain rectangle. Not an ISO patch."""
import base64, hashlib, json, sys, zlib
from pathlib import Path
from PIL import Image

def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    if len(sys.argv)!=3: raise SystemExit("usage: python aplicar_region.py p006_state2.png output.png")
    source,output=map(Path,sys.argv[1:])
    if output.exists() or source.resolve()==output.resolve(): raise ValueError("new output required")
    m=json.loads(Path(__file__).with_name("region.json").read_text())
    if sha(source.read_bytes())!=m["approved_manual_png_sha256"]: raise ValueError("manual source hash differs; do not overwrite prior corrections")
    packed=zlib.decompress(base64.b64decode(m["data"],validate=True))
    if len(packed)!=4864: raise ValueError("length")
    colors=[bytes(c) for c in m["palette"]]
    data=b"".join(colors[i] for p in packed for i in (p&15,p>>4))
    if sha(data)!=m["rgba_sha256"]: raise ValueError("region hash")
    im=Image.open(source).convert("RGBA")
    if im.size!=(512,256): raise ValueError("dimensions")
    old=im.tobytes()
    im.paste(Image.frombytes("RGBA",(256,38),data),(256,218))
    new=im.tobytes()
    for y in range(256):
        start=y*512*4
        n=(512 if y<218 else 256)*4
        if old[start:start+n]!=new[start:start+n]: raise ValueError("unrelated pixel change")
    im.save(output)
    if Image.open(output).convert("RGBA").tobytes()!=new: raise ValueError("readback")
if __name__=="__main__": main()
