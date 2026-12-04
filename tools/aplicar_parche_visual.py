#!/usr/bin/env python3
"""Apply or undo the D2-XOR-1 visual patch to a new ISO; no dependencies."""
import argparse, base64, hashlib, json, os, shutil, tempfile, zlib
from pathlib import Path
def digest(data): return hashlib.sha256(data).hexdigest()
def hashfile(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for buf in iter(lambda:f.read(8*1024*1024),b""): h.update(buf)
    return h.hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--patch",type=Path,default=Path(__file__).with_name("parche_visual.json"))
    p.add_argument("--reverse",action="store_true")
    a=p.parse_args()
    patch=json.loads(a.patch.read_text(encoding="utf-8"))
    if patch["format"]!="D2-XOR-1": raise ValueError("Formato de parche incorrecto")
    oldkey,newkey=("sha256_modified","sha256_original") if a.reverse else ("sha256_original","sha256_modified")
    source_hash,target_hash=(patch["modified_iso_sha256"],patch["iso_sha256"]) if a.reverse else (patch["iso_sha256"],patch["modified_iso_sha256"])
    if a.source.resolve()==a.output.resolve() or a.output.exists(): raise ValueError("La salida debe ser una ruta nueva.")
    if a.source.stat().st_size!=patch["iso_size"] or hashfile(a.source)!=source_hash: raise ValueError("ISO de origen incompatible.")
    # Validate all ranges and deltas before creating output.
    changes=[];last=0
    with a.source.open("rb") as f:
        for r in sorted(patch["records"],key=lambda r:r["offset"]):
            o,n=r["offset"],r["size"]
            if o<last or n<=0 or o+n>patch["iso_size"]: raise ValueError("Rango inválido")
            last=o+n;f.seek(o);old=f.read(n)
            if digest(old)!=r[oldkey]: raise ValueError("Hash original incorrecto: "+r["name"])
            xor=zlib.decompress(base64.b64decode(r["xor_zlib_base64"],validate=True))
            if len(xor)!=n: raise ValueError("Delta inválido")
            new=bytes(x^y for x,y in zip(old,xor))
            if digest(new)!=r[newkey]: raise ValueError("Hash destino incorrecto: "+r["name"])
            changes.append((o,new,r))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".d2-",suffix=".tmp",dir=a.output.parent)
    os.close(fd);tmp=Path(tmp)
    try:
        shutil.copyfile(a.source,tmp)
        with tmp.open("r+b") as f:
            for o,new,r in changes:
                f.seek(o);f.write(new)
        if hashfile(tmp)!=target_hash: raise ValueError("Hash final incorrecto")
        with tmp.open("rb") as f:
            for o,new,r in changes:
                f.seek(o)
                if f.read(len(new))!=new: raise ValueError("Relectura incorrecta")
        if a.output.exists(): raise FileExistsError(a.output)
        tmp.rename(a.output)
    finally:
        if tmp.exists(): tmp.unlink()
    print(f"OK: {len(changes)} recursos; SHA-256 {target_hash}")
if __name__=="__main__":main()
