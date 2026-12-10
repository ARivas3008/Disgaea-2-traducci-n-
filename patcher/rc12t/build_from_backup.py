#!/usr/bin/env python3
"""Developer build from exact recovered RC12P backup; never ships a ROM."""
import argparse, hashlib, json, os, pathlib, shutil, subprocess, tempfile, zipfile
HERE=pathlib.Path(__file__).resolve().parent
BACKUP="9e477352087963f304e52352e2f0ba1ee58535114cca0b25757b1984ed0c3504"
BASEDELTA="7878612e110d8b621311b7fe01dbb5c77e9a44ae8aceb4b80e1028cdc932d164"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("backup",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();need(not a.output.exists(),"Output already exists")
    with a.backup.open("rb") as f:need(hashlib.file_digest(f,"sha256").hexdigest()==BACKUP,"Exact RC12P recovery ZIP required")
    manifest=json.loads((HERE/"manifest_expected.json").read_text())
    names={manifest["base"]["delta"],manifest["font_base"]["delta"]}
    names.update(v["delta"] for v in manifest["dlc"]+manifest["font_dlc"])
    need(len(names)==12,"Delta inventory")
    with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(a.backup) as z:
        root=pathlib.Path(d)/"src";shutil.copytree(HERE,root)
        for n in sorted(names):
            matches=[i for i in z.infolist() if not i.is_dir() and pathlib.PurePosixPath(i.filename).name==n]
            need(len(matches)==1,"Missing or duplicate backup asset: "+n)
            b=z.read(matches[0]);need(b[:2]==b"\x1f\x8b","Not a gzip delta: "+n)
            if n==manifest["base"]["delta"]:need(sha(b)==BASEDELTA,"Base delta pin")
            (root/"assets"/n).write_bytes(b)
        (root/"assets"/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        env={**os.environ,"CGO_ENABLED":"0"}
        subprocess.run(["go","test","./menus"],cwd=root,env=env,check=True)
        env.update(GOOS="windows",GOARCH="amd64")
        exe=pathlib.Path(d)/"RC12T.exe"
        subprocess.run(["go","build","-trimpath","-ldflags=-H windowsgui -s -w","-o",str(exe),"."],cwd=root,env=env,check=True)
        with a.output.open("xb") as f,exe.open("rb") as g:shutil.copyfileobj(g,f)
        print("Candidate compiled; runtime certification still required.",a.output.stat().st_size,sha(a.output.read_bytes()))
if __name__=="__main__":main()
