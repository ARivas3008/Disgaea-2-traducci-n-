#!/usr/bin/env python3
"""Recrear fuentes críticas P15Q desde ZIP P15P exacto."""
import argparse,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"engine.go":"0accfe772f8857dbc21d5cef779efa459399c9dfd62209e523aeded029155cdc","main_windows.go":"c4dd21b6c5f9d31d6d5416d451d52d408bd50c66a9976e209224dce4e6e607ce","full_install_test.go":"f532b5127c0479c0c529217217f7125685a94d374d2363834c3d85cd27d7ce94","p15q_test.go":"e3dc2de2acba90c812daf5b6fd327f8ec2f5c60f3e9649b34b43495457de01f2","assets/overlay_manifest.json":"2b80a2652db1ace60af2182155cd65868edf6ddca8f5dfde48dbac9c94158376"}
CHANGES=[[" P15PSHA string `json:\"p15p_sha256\"`"," P15PSHA string `json:\"p15p_sha256\"`\n P15Q []Overlay `json:\"p15q\"`\n P15QSHA string `json:\"p15q_sha256\"`"],["&&p.P15PSHA==\"152869f17b3d119c471a6ce6016898dab70d60f6f2ea9c484d4d9013089a0d35\",\"Inventario acumulativo\")","&&p.P15PSHA==\"152869f17b3d119c471a6ce6016898dab70d60f6f2ea9c484d4d9013089a0d35\"&&len(p.P15Q)==1&&p.P15QSHA==\"1cdb5ca061443db0c90dcde0ade126f6a6eb888a9df9aeacd2cddcc1482ffc3d\",\"Inventario acumulativo\")"],["final:=hashFile(f);must(final==p.P15PSHA,\"ISO P15P no coincide\")","must(hashFile(f)==p.P15PSHA,\"ISO P15P no coincide\");update(\"Ajustando cabeceras dinamicas P15Q...\",92);applyOverlays(f,p.P15Q);final:=hashFile(f);must(final==p.P15QSHA,\"ISO P15Q no coincide\")"],["\"version\":\"RC13D-P15P experimental\"","\"version\":\"RC13D-P15Q experimental\",\"p15p_sha256_verified\":p.P15PSHA,\"p15q_dlc_changes\":false"],["QA_P15P.json","QA_P15Q.json"],["Disgaea 2 - Espanol (RC13D-P15P Experimental)","Disgaea 2 - Espanol (RC13D-P15Q Experimental)"],["Completado. Candidata experimental P15P.","Completado. Candidata experimental P15Q."]]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15p_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15p_zip.read_bytes())=="c6cbf14ad0e6cce264d9b439929a20401906cd3350f50599721ec5b7a572ae94","ZIP P15P exacto")
    need(not a.output.exists(),"directorio de salida nuevo")
    with zipfile.ZipFile(a.p15p_zip) as z:
        need(z.testzip() is None and len(z.namelist())==126,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15Q.json").read_text())
    P,Q=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"];b=(ROOT/"deltas"/n).read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15p_sha256"]==P and len(m["p15p"])==1,"cadena P15P")
    m.update(version="RC13D-P15Q experimental",p15q=plan["overlays"],p15q_sha256=Q)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15P",b"P15Q")
    files["full_install_test.go"]=files["full_install_test.go"].replace(b"p.P15PSHA",b"p.P15QSHA")
    files["p15q_test.go"]=(ROOT/"p15q_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15Q: 5/5 fuentes críticas verificadas")
if __name__=="__main__":main()
