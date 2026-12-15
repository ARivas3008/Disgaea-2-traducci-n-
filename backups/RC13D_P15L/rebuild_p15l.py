#!/usr/bin/env python3
"""Recrear los inputs de compilación P15L desde el ZIP P15K exacto."""
import argparse, hashlib, json, pathlib, zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"engine.go":"1dba9b01abf78936f6af270d80e0a20e29e549199e8054386fe5009eca734587","main_windows.go":"9c8e87d310ec495da02bb673c9a8473e2c2ebc54d6cc6cd5b887142d1e13cc66","full_install_test.go":"4a542bebd43b9fdcf7819e92663cfd63425cbd704fd67718b51ec9df2cc0401d","p15l_test.go":"7b19f592fd80799378f92755087051dd964d57f93ab5e3975038b060a6dec43b","assets/overlay_manifest.json":"65e159061c6622e05f23515a31bf9759913ac71962f33e455be288d6afc8d32f"}
CHANGES=[[" P15KSHA string `json:\"p15k_sha256\"`"," P15KSHA string `json:\"p15k_sha256\"`\n P15L []Overlay `json:\"p15l\"`\n P15LSHA string `json:\"p15l_sha256\"`"],["&&p.P15KSHA==\"c5fa5e4112621572ac666ff8ece98f6b1142b4305e12465cc590da5a19fb8245\",\"Inventario acumulativo\")","&&p.P15KSHA==\"c5fa5e4112621572ac666ff8ece98f6b1142b4305e12465cc590da5a19fb8245\"&&len(p.P15L)==1&&p.P15LSHA==\"0016dc08ceacfe16597a12187a3d3f707e9612ab381951b83e29ef206e994d25\",\"Inventario acumulativo\")"],["final:=hashFile(f);must(final==p.P15KSHA,\"ISO P15K no coincide\")","must(hashFile(f)==p.P15KSHA,\"ISO P15K no coincide\");update(\"Ajustando carteles de ataques P15L...\",87);applyOverlays(f,p.P15L);final:=hashFile(f);must(final==p.P15LSHA,\"ISO P15L no coincide\")"],["\"version\":\"RC13D-P15K experimental\"","\"version\":\"RC13D-P15L experimental\",\"p15k_sha256_verified\":p.P15KSHA,\"p15l_dlc_changes\":false"],["QA_P15K.json","QA_P15L.json"],["Disgaea 2 - Espanol (RC13D-P15K Experimental)","Disgaea 2 - Espanol (RC13D-P15L Experimental)"],["Completado. Candidata experimental P15K.","Completado. Candidata experimental P15L."]]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15k_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15k_zip.read_bytes())=="a0fe1ff9f4ae7d888659ea0694855233bf04608f1af985800253cd86bc3c2d32","exact P15K ZIP")
    need(not a.output.exists(),"new output directory")
    with zipfile.ZipFile(a.p15k_zip) as z:
        need(z.testzip() is None and len(z.namelist())==91,"ZIP inventory")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15L.json").read_text())
    K,L=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"];b=(ROOT/"deltas"/n).read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15k_sha256"]==K and len(m["p15k"])==2,"P15K chain")
    m.update(version="RC13D-P15L experimental",p15l=plan["overlays"],p15l_sha256=L)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimage "+old[:40])
        e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15K",b"P15L")
    files["full_install_test.go"]=files["full_install_test.go"].replace(b"p.P15KSHA",b"p.P15LSHA")
    files["p15l_test.go"]=(ROOT/"p15l_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"source SHA "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"unsafe path")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15L build-critical SHA verified")
if __name__=="__main__":main()
