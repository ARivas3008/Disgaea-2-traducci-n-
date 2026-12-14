#!/usr/bin/env python3
"""Developer recovery of P14, not a new P15 release."""
import argparse, hashlib, io, json, os, shutil, subprocess, tarfile, tempfile, zipfile
from pathlib import Path
import sys

P14 = "a7a32c80da901727be925d246a467249341f2926"
ORIGINAL = (854360064, "afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55")
TARGET = "ab782b4acfaf7070f088848fe0f379c0238de2b7741cb2eaa22a0b1989904813"

def require(ok, msg):
    if not ok: raise ValueError(msg)

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def verify_file(path, size, digest):
    require(path.is_file(), "Missing: "+str(path))
    require(path.stat().st_size == size and sha(path) == digest, "Incorrect size or SHA: "+str(path))

def verify_payloads(root, items):
    require(len(items) == 14 and len({i["path"] for i in items}) == 14, "14 distinct historical inputs required")
    for i in items:
        verify_file(root/i["path"], i["bytes"], i["sha256"])

GO_TEST = r"""package main
import ("os";"path/filepath";"testing";"fmt";"encoding/json")
func TestP14CleanInstall(t *testing.T) {
 iso:=os.Getenv("D2_P14_ORIGINAL")
 out:=os.Getenv("D2_P14_STAGE")
 dlc:=os.Getenv("D2_P14_DLC")
 qa:=os.Getenv("D2_P14_QA")
 if iso==""||out==""||qa==""{t.Fatal("Required inputs missing")}
 dest,e:=runPatch(iso,dlc,out,nil);if e!=nil{t.Fatal(e)}
 f,e:=checkFile(filepath.Join(dest,"Disgaea 2 - Espanol.iso"),"ab782b4acfaf7070f088848fe0f379c0238de2b7741cb2eaa22a0b1989904813",862767104)
 if e!=nil{t.Fatal(e)};f.Close()
 if dlc!=""{
  raw,e:=os.ReadFile(qa);if e!=nil{t.Fatal(e)}
  var v struct{Hashes []string `json:"dlc_hashes"`}
  if e=json.Unmarshal(raw,&v);e!=nil||len(v.Hashes)!=18{t.Fatal("DLC QA")}
  for i,h:=range v.Hashes{f,e:=checkFile(filepath.Join(dest,"ULJS00183",fmt.Sprintf("DL_JP_%02d.EDAT",i)),h,-1);if e!=nil{t.Fatal(e)};f.Close()}
  m,e:=readManifest();if e!=nil{t.Fatal(e)}
  f,e:=checkFile(filepath.Join(dest,"ULJS00183","PARAM.PBP"),m.PBPHash,-1);if e!=nil{t.Fatal(e)};f.Close()
 }
}
"""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo",type=Path)
    p.add_argument("input",type=Path,help="authentic P14 EXE or backup ZIP")
    p.add_argument("original",type=Path,help="complete original Japanese ISO")
    p.add_argument("output",type=Path,help="new directory for baseline recovery only")
    p.add_argument("--dlc",type=Path)
    a=p.parse_args()
    repo=a.repo.resolve();original=a.original.resolve();out=a.output.resolve()
    verify_file(original,*ORIGINAL)
    require(not out.exists(),"Output already exists")
    items=json.loads((repo/"backups/RC13C/MANIFEST.json").read_text())["binaries"]
    qa=repo/"backups/RC13D_P14/Delta_y_Fuentes/auditoria/P14/QA_RC13D_P14.json"
    verify_file(qa,1945,"744daacc65310fb1eaa469cd5307107a10ce2f7fa1cc40c69d2cf7c3aa15e448")
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        w=Path(temp)
        rec=w/"recovered"
        subprocess.run([sys.executable,str(repo/"rom_hacking/v94_rc13d_layout/recover_p14.py"),
                        str(a.input.resolve()),str(repo),str(rec)],check=True)
        verify_payloads(rec,items)
        archive=subprocess.check_output(["git","-C",str(repo),"archive","--format=tar",P14,"patcher/rc12t"])
        with tarfile.open(fileobj=io.BytesIO(archive)) as t:
            t.extractall(w,filter="data")
        root=w/"patcher/rc12t"
        for i in items:
            dest=root/i["path"];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(rec/i["path"],dest)
        shutil.copyfile(rec/"assets/manifest.json",root/"assets/manifest.json")
        verify_payloads(root,items)
        # Actual original -> P14 through the existing accumulated engine.
        test=root/"p14_clean_install_recovery_test.go";test.write_text(GO_TEST,encoding="utf-8")
        env={k:v for k,v in os.environ.items() if k not in ("GOOS","GOARCH")}
        env.update(CGO_ENABLED="0",D2_P14_ORIGINAL=str(original),D2_P14_QA=str(qa))
        logs=[]
        for dlc in ([None,a.dlc.resolve()] if a.dlc else [None]):
            stage=w/("with_dlc" if dlc else "base");stage.mkdir()
            env.update(D2_P14_STAGE=str(stage),D2_P14_DLC=str(dlc or ""))
            result=subprocess.run(["go","test","-count=1","-run","^TestP14CleanInstall$","-v","."],cwd=root,env=env,check=True,capture_output=True,text=True)
            logs.append(result.stdout+result.stderr)
            shutil.rmtree(stage)
        test.unlink()
        exe=w/"Disgaea2_RC13D_P14_Reconstruido.exe"
        env.update(GOOS="windows",GOARCH="amd64")
        subprocess.run(["go","build","-trimpath","-ldflags=-H windowsgui -s -w","-o",str(exe),"."],cwd=root,env=env,check=True)
        # Preserve every build source, all historical payloads, and exact hashes.
        package=w/"Disgaea2_RC13D_P14_Fuentes_Deltas_Completos.zip"
        inventory=[{"path":str(f.relative_to(root).as_posix()),"bytes":f.stat().st_size,"sha256":sha(f)}
                   for f in sorted(root.rglob("*")) if f.is_file()]
        report={"version":"P14 recovered baseline, NOT P15","source_commit":P14,
                "target_iso_sha256":TARGET,"clean_install_base":True,"clean_install_dlc":bool(a.dlc),
                "runtime_certified":False,"release_allowed":False,
                "exe":{"bytes":exe.stat().st_size,"sha256":sha(exe)},"files":inventory}
        with zipfile.ZipFile(package,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for i in inventory:z.write(root/i["path"],"patcher/rc12t/"+i["path"])
            z.writestr("RECOVERY_REPORT.json",json.dumps(report,indent=2))
            z.writestr("CLEAN_INSTALL.log","\n".join(logs))
        with zipfile.ZipFile(package) as z:
            require(z.testzip() is None,"ZIP CRC")
            for i in inventory:
                data=z.read("patcher/rc12t/"+i["path"])
                require(len(data)==i["bytes"] and hashlib.sha256(data).hexdigest()==i["sha256"],"ZIP member")
        out.mkdir(exist_ok=False)
        try:
            shutil.copyfile(exe,out/exe.name);shutil.copyfile(package,out/package.name)
            (out/"SHA256SUMS.txt").write_text(f"{sha(exe)}  {exe.name}\n{sha(package)}  {package.name}\n")
        except BaseException:
            shutil.rmtree(out)
            raise
    print("P14 baseline recovered. P15 native fixes and runtime QA are still pending.")

if __name__=="__main__":
    main()
