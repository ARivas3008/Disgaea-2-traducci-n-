#!/usr/bin/env python3
"""Disgaea 2 PSP TXP decoder, lossless index/palette round-trip (V55).
Usage: python txp_v55.py game.iso V53_NISPACK.tsv output_dir
Requires Pillow; does not modify the ISO.
"""
import argparse
import csv
import hashlib
import struct
from pathlib import Path
from PIL import Image

def sha(data):
    return hashlib.sha256(data).hexdigest()

def decode(raw):
    if len(raw) < 16:
        raise ValueError("short header")
    w,h,mode,aux,n,a,b,c = struct.unpack("<8H", raw[:16])
    if not w or not h or mode not in (16,256) or not 0<n<=mode:
        raise ValueError("unsupported TXP header")
    bits = 4 if mode == 16 else 8
    end = 16+4*n
    palette = raw[16:end]
    packed = raw[end:]
    expected = (w*h*bits+7)//8
    if len(palette)!=4*n or len(packed)!=expected:
        raise ValueError("invalid TXP size")
    indices = (bytes(v for byte in packed for v in (byte&15,byte>>4))
               if bits==4 else packed)
    if len(indices)!=w*h or max(indices)>=n:
        raise ValueError("invalid index plane")
    return w,h,bits,palette,indices

def encode(header,palette,indices,bits):
    if bits==4:
        if len(indices)%2 or any(v>15 for v in indices):
            raise ValueError("invalid 4-bit indices")
        packed = bytes(indices[i]|(indices[i+1]<<4)
                       for i in range(0,len(indices),2))
    elif bits==8:
        packed = bytes(indices)
    else:
        raise ValueError("unsupported index width")
    return header+palette+packed

def main():
    p=argparse.ArgumentParser()
    p.add_argument("iso",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with args.manifest.open(encoding="utf-8-sig",newline="") as f:
        entries=[r for r in csv.DictReader(f,delimiter="\t")
                 if r["nombre"].lower().endswith(".txp")]
    if len(entries)!=224:
        raise ValueError("expected 224 TXP records")
    results=[]
    with args.iso.open("rb") as iso:
        for r in entries:
            iso.seek(int(r["offset_iso"]))
            raw=iso.read(int(r["bytes"]))
            if len(raw)!=int(r["bytes"]) or sha(raw)!=r["sha256"]:
                raise ValueError("source hash mismatch: "+r["nombre"])
            w,h,bits,pal,idx=decode(raw)
            rebuilt=encode(raw[:16],pal,idx,bits)
            if rebuilt!=raw:
                raise ValueError("round-trip mismatch: "+r["nombre"])
            colors=[pal[i:i+4] for i in range(0,len(pal),4)]
            rgba=b"".join(colors[i] for i in idx)
            img=Image.frombytes("RGBA",(w,h),rgba)
            folder=args.out/"png"/Path(r["recurso"]).stem
            folder.mkdir(parents=True,exist_ok=True)
            target=folder/(r["indice"]+"_"+Path(r["nombre"]).stem+".png")
            img.save(target)
            with Image.open(target) as reread:
                if reread.size!=(w,h) or reread.convert("RGBA").tobytes()!=rgba:
                    raise ValueError("PNG pixel mismatch")
            results.append([r["recurso"],r["indice"],r["nombre"],r["offset_iso"],
                len(raw),w,h,bits,len(colors),len(set(idx)),sha(raw),
                sha(rebuilt),sha(rgba),sha(target.read_bytes()),"OK"])
    if len({tuple(r[:2]) for r in results})!=224:
        raise ValueError("duplicate keys")
    with (args.out/"V55_TXP_QA.tsv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,delimiter="\t",lineterminator="\n")
        writer.writerow(["recurso","indice","nombre","offset_iso","bytes","ancho",
            "alto","bits_indice","entradas_paleta","indices_usados","sha256_original",
            "sha256_reconstruido","sha256_rgba","sha256_png","estado"])
        writer.writerows(results)
    print(f"{len(results)}/{len(entries)} TXP: exact round-trip and PNG RGBA verified")

if __name__=="__main__":
    main()
