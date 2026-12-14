#!/usr/bin/env python3
"""Audit user-provided P14 source delta and visual catalog. No ROM writes."""
import argparse, csv, hashlib, io, json, subprocess, sys, tempfile, zipfile
from pathlib import Path
from PIL import Image

PINS = {
    "delta": (14506, "c26a7e23463f9cd50900b9497073e3a71f11c477576bf0955e0a58bd16208211"),
    "visual": (6426892, "c6d814835ba4e53fba3dee6e9b588d74e7394e4a8c6da0b1655b30d446d019ff"),
}
SOURCES = {
    "engine.go": "41012544629c5ffadb53927e6851576b7fba7de7",
    "main_windows.go": "e2c575821af2332054a7a25a42dac6081e674fdc",
    "menus/page_toggle25.go": "dc6ebe34874b9d770d1894f51299440fb7d7cf7a",
    "menus/page_toggle25_plan.json": "455ce2741bdb606c637962555eb8b6742e10effb",
    "menus/page_toggle25_test.go": "639e41d097f0d15bb121792dbf5a266351ceb87d",
}
def need(ok, msg):
    if not ok:
        raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def git_blob(b):return hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
def check_zip(path,kind):
    n,h=PINS[kind]
    need(path.stat().st_size==n and sha(path.read_bytes())==h,kind+" ZIP pin")
    z=zipfile.ZipFile(path)
    need(z.testzip() is None,kind+" CRC")
    return z
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("delta",type=Path);p.add_argument("visual",type=Path)
    p.add_argument("repo",type=Path)
    a=p.parse_args()
    with check_zip(a.delta,"delta") as z:
        need(len(z.infolist())==10,"delta inventory")
        for path,h in SOURCES.items():
            v=z.read("patcher/"+path)
            need(git_blob(v)==h and v==(a.repo/"patcher/rc12t"/path).read_bytes(),"source mismatch "+path)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            script=root/"test_page_toggle25.py";script.write_bytes(z.read("reconstruccion/test_page_toggle25.py"))
            plan=root/"plan.json";plan.write_bytes(z.read("patcher/menus/page_toggle25_plan.json"))
            # Only execute the exact known audit script from the pinned ZIP.
            need(git_blob(script.read_bytes())=="6b510f6a092254481797916a2231858867de5dfa","test script pin")
            result=subprocess.run([sys.executable,str(script),str(plan)],capture_output=True,text=True,check=True)
            need(result.stdout.strip()=="PASS 404 simulated frame cases","simulation result")
    with check_zip(a.visual,"visual") as z:
        rows=list(csv.DictReader(io.StringIO(z.read("INDICE.tsv").decode("utf-8-sig")),delimiter="\t"))
        need(len(rows)==160 and len({r["archivo_png"] for r in rows})==160,"catalog inventory")
        pairs={}
        for r in rows:
            b=z.read(r["archivo_png"])
            with Image.open(io.BytesIO(b)) as img:
                rgba=img.convert("RGBA")
                need(sha(b)==r["sha256_png"] and sha(rgba.tobytes())==r["sha256_rgba"] and
                     rgba.size==(int(r["ancho"]),int(r["alto"])),"PNG "+r["archivo_png"])
            pairs.setdefault(r["identificador"],{})[r["edicion"]]=r["sha256_rgba"]
        need(len(pairs)==80 and all(set(x)=={"JP","EN"} for x in pairs.values()),"JP/EN pairs")
        same=sum(x["JP"]==x["EN"] for x in pairs.values())
        need(same==32,"pair identity")
    print(json.dumps({"source_files_matched":5,"simulated_cases":404,"png_verified":160,
        "pairs":80,"identical_rgba_pairs":32,"different_rgba_pairs":48,
        "historical_payloads_recovered":0,"runtime_certified":False},indent=2))
if __name__=="__main__":main()
