#!/usr/bin/env python3
"""Recrear fuentes críticas P15O desde el ZIP P15N exacto."""
import argparse,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"engine.go":"6b025f1cf39e49e70d9e21ca072e4940d00ae80e7b681aba9e697b21c94bd386","main_windows.go":"c4b864acf339ccc4551f1954aac361c817b220a498f124edbd3708295657d2be","full_install_test.go":"fa772777a6c8139f1aeacda549dae9b56f6d715765757eccb16b20514cb7c6c6","p15o_test.go":"0ab2daf16210c56e1b1bd852e94d5b1911e21e0180e4c59a2848fad994dc386c","assets/overlay_manifest.json":"58c94fbff9a5fa7cde7980e57e22dd4b6eee85854b7d34a0fff1ae142b6be130"}
CHANGES=[[" P15NSHA string `json:\"p15n_sha256\"`"," P15NSHA string `json:\"p15n_sha256\"`\n P15O []Overlay `json:\"p15o\"`\n P15OSHA string `json:\"p15o_sha256\"`"],["&&p.P15NSHA==\"17bcb4e90fc230ad3d98b5a0f060519174ac4b29783fd15aa22212620abffb91\",\"Inventario acumulativo\")","&&p.P15NSHA==\"17bcb4e90fc230ad3d98b5a0f060519174ac4b29783fd15aa22212620abffb91\"&&len(p.P15O)==1&&p.P15OSHA==\"1aa0e5004c75e12fbf8b64d0b9f4e640ccd258ca2677f84a673fb665b3ceb0a8\",\"Inventario acumulativo\")"],["final:=hashFile(f);must(final==p.P15NSHA,\"ISO P15N no coincide\")","must(hashFile(f)==p.P15NSHA,\"ISO P15N no coincide\");update(\"Ajustando carteles de confirmacion P15O...\",90);applyOverlays(f,p.P15O);final:=hashFile(f);must(final==p.P15OSHA,\"ISO P15O no coincide\")"],["\"version\":\"RC13D-P15N experimental\"","\"version\":\"RC13D-P15O experimental\",\"p15n_sha256_verified\":p.P15NSHA,\"p15o_dlc_changes\":false"],["QA_P15N.json","QA_P15O.json"],["Disgaea 2 - Espanol (RC13D-P15N Experimental)","Disgaea 2 - Espanol (RC13D-P15O Experimental)"],["Completado. Candidata experimental P15N.","Completado. Candidata experimental P15O."]]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15n_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15n_zip.read_bytes())=="d70b76a401ec6bd6e4ad2a4be71dae5a0c763db44dd2362c93c65a5737ba63c8","ZIP P15N exacto")
    need(not a.output.exists(),"directorio de salida nuevo")
    with zipfile.ZipFile(a.p15n_zip) as z:
        need(z.testzip() is None and len(z.namelist())==114,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15O.json").read_text())
    N,O=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"];b=(ROOT/"deltas"/n).read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15n_sha256"]==N and len(m["p15n"])==2,"cadena P15N")
    m.update(version="RC13D-P15O experimental",p15o=plan["overlays"],p15o_sha256=O)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15N",b"P15O")
    files["full_install_test.go"]=files["full_install_test.go"].replace(b"p.P15NSHA",b"p.P15OSHA")
    files["p15o_test.go"]=(ROOT/"p15o_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15O: 5/5 fuentes críticas verificadas")
if __name__=="__main__":main()
