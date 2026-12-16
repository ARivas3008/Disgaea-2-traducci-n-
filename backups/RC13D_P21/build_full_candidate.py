#!/usr/bin/env python3
"""Internal FULL assembly from authenticated P20 source archive and JP originals.
A01-A07 + experimental A08B/A11 only. A09/A10 and PPSSPP/Windows QA remain open.
No commercial ISO/EDAT is exported. This is not a release or a user installer.
"""
import argparse, json, os, pathlib, shutil, subprocess, sys, tempfile, zipfile
from p21_stage_delta import digest, sha, stage, require
from recover_full import JP, SIZE, STAGES, check, run
from a11_dlc_banners import build as build_dlc
HERE=pathlib.Path(__file__).resolve().parent
ARCHIVE="f2675756b36ef4fa57736ff4c5d6fb83ce89b4bbb73e0822f00dc97bf055d197"
P20=STAGES[0][1]
def extract(z,path):
    require(digest(z)==ARCHIVE and z.stat().st_size==29121716,"P20 FULL archive mismatch")
    with zipfile.ZipFile(z) as f:
        require(f.testzip() is None,"ZIP CRC failure")
        for member in f.infolist():
            p=pathlib.PurePosixPath(member.filename)
            require(not p.is_absolute() and ".." not in p.parts and "\\" not in member.filename,"unsafe path")
            require((member.external_attr>>16)&0o170000!=0o120000,"symlink in archive")
        f.extractall(path)
    roots=[p.parent for p in path.rglob("go.mod") if (p.parent/"engine.go").is_file() and (p.parent/"assets/manifest.json").is_file()]
    require(len(roots)==1,"ambiguous historical Go source tree")
    return roots[0]
def go_build(root,exe,windows=False):
    env=os.environ.copy();env.update(GOOS="windows" if windows else "linux",GOARCH="amd64",CGO_ENABLED="0",GOPROXY="off",GOSUMDB="off")
    args=["go","build","-trimpath","-o",str(exe)]
    if windows:args+=["-ldflags=-H=windowsgui"]
    subprocess.run(args+["."],cwd=root,env=env,check=True)
def assemble(archive,jp,dlc,out):
    require(__debug__ and not out.exists() and out.parent.is_dir(),"output exists or invalid execution")
    check(jp,854360064,JP)
    for t in ("go","c++","clang","ld.lld","llvm-objcopy"):
        require(shutil.which(t),f"missing {t}")
    require(shutil.disk_usage(out.parent).free>=6*SIZE,"insufficient workspace")
    with tempfile.TemporaryDirectory(prefix="p21_full_",dir=out.parent) as td:
        w=pathlib.Path(td);root=extract(archive,w/"historical")
        assets=root/"assets";mf=assets/"manifest.json";m=json.loads(mf.read_text())
        require(len(m["stages"])==25 and m["target_sha"]==P20 and m["target_size"]==SIZE,"historical manifest mismatch")
        require(len(list(assets.iterdir()))==103,"historical asset count")
        original=dict(m["original"])
        require(original["source_sha256"]==JP and original["source_bytes"]==854360064,"original manifest mismatch")
        before={p.name:digest(p) for p in assets.iterdir()}
        old_go=w/"p20-linux";go_build(root,old_go)
        previous=w/"P20.iso";run([old_go,jp,previous]);check(previous,SIZE,P20)
        p20_dlc=w/"p20_dlc";run([old_go,"--dlc",dlc,p20_dlc])
        comp=w/"compress";opt=w/"compress_opt"
        run(["c++","-O2","-std=c++17",HERE.parent.parent/"rom_hacking/v93_s02/compress.cpp","-o",comp])
        run(["c++","-O3","-std=c++17",HERE/"compress_opt.cpp","-o",opt])
        def append(target,name,oldsha,newsha):
            s,ds=stage(previous,target,name,oldsha,newsha)
            for k,v in ds.items():
                require(not (assets/k).exists(),"asset collision")
                (assets/k).write_bytes(v)
                require(digest(assets/k)==sha(v),"asset write mismatch")
            m["stages"].append(s);m["target_sha"]=newsha
        last=P20
        for name,expected in STAGES[1:]:
            target=w/(name+".iso")
            if name=="A01":args=[HERE/"rebuild_a01_d01.py",name,previous,target,comp]
            elif name in ("A02","A03"):args=[HERE/"rebuild_a02_a03.py",name,previous,target,comp]
            else:args=[HERE/("rebuild_"+name.lower()+".py"),previous,target]
            run([sys.executable,*args]);check(target,SIZE,expected)
            append(target,name,last,expected)
            previous.unlink();previous=target;last=expected
        target=w/"A08B.iso"
        run([sys.executable,HERE/"rebuild_a08_experimental.py",jp,previous,target,opt])
        require(target.stat().st_size==SIZE,"A08B size")
        final=digest(target);append(target,"A08B",last,final)
        previous.unlink()
        jp_start=w/"jp_start.lzs"
        with jp.open("rb") as f:f.seek(249824*2048);jp_start.write_bytes(f.read(5012594))
        ddir=w/"a11_assets"
        build_dlc(jp_start,p20_dlc,assets/"dlc_manifest.json",ddir,opt)
        plan=json.loads((ddir/"a11_banner_dlc.json").read_text())
        rows=plan["variants"];require(len(rows)==5,"A11 manifest")
        for r in rows:
            name=r["delta"];require(not (assets/name).exists() and digest(ddir/name)==r["delta_sha"],"DLC asset mismatch")
            shutil.copyfile(ddir/name,assets/name)
        name="banner_a11_dlc.json";require(not (assets/name).exists(),"DLC manifest collision")
        (assets/name).write_text(json.dumps(rows,indent=2))
        g=root/"dlc.go";text=g.read_text()
        old='banners20,e:=bannerDLCManifest("banner_p20_dlc.json");if e!=nil{return e}'
        hook='out,e=patchBannerDLC(out,banners20[j],v.First,v.Last);if e!=nil{return e}'
        require(text.count(old)==text.count(hook)==1,"historical Go DLC hook mismatch")
        text=text.replace(old,old+'\n banners21,e:=bannerDLCManifest("banner_a11_dlc.json");if e!=nil{return e}')
        text=text.replace(hook,hook+'\n  out,e=patchBannerDLC(out,banners21[j],v.First,v.Last);if e!=nil{return e}')
        g.write_text(text.replace("18 DLC P14 + carteles P20","18 DLC históricos + carteles A11"))
        gui=root/"main_windows.go";s=gui.read_text();require("P20" in s,"GUI version mismatch")
        gui.write_text(s.replace("P20","P21_A08B_A11").replace("¿Continuar?","A09/A10 y pruebas visuales pendientes. ¿Continuar?"))
        require(m["original"]==original and len(m["stages"])==33,"stage count or original changed")
        require(all(digest(assets/k)==v for k,v in before.items() if k!="manifest.json"),"historical asset changed")
        mf.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")))
        new_go=w/"p21-linux";go_build(root,new_go)
        actual=w/"verified.iso";run([new_go,jp,actual]);check(actual,SIZE,final)
        actual_dlc=w/"verified_dlc";run([new_go,"--dlc",dlc,actual_dlc])
        require(digest(actual_dlc/"PARAM.PBP")==plan["param_sha"],"PARAM changed")
        for r in rows:
            for i in range(r["first"],r["last"]):require(digest(actual_dlc/f"DL_JP_{i:02}.EDAT")==r["after"],"DLC target mismatch")
        require(len(list(actual_dlc.iterdir()))==19,"DLC output count")
        # Internal build only, no release. Preserve the source and verified resources.
        exe=w/"Disgaea2_P21_A08B_A11_INTERNAL.exe";go_build(root,exe,True)
        result=w/"candidate";result.mkdir()
        shutil.copytree(root,result/"source")
        shutil.copyfile(exe,result/exe.name)
        report=dict(scope="internal candidate, A09/A10 and PPSSPP/Windows runtime pending",original_sha=JP,iso_sha=final,iso_size=SIZE,stages=33,dlc_verified=18,exe_sha=digest(exe),exe_size=exe.stat().st_size,release_allowed=False)
        (result/"QA.json").write_text(json.dumps(report,indent=2))
        require(not out.exists(),"output appeared")
        result.rename(out)
        print(json.dumps(report,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("p20_archive","jp_iso","jp_dlc","out"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args();assemble(*(getattr(a,k).resolve() for k in ("p20_archive","jp_iso","jp_dlc","out")))
