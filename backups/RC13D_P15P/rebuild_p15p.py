#!/usr/bin/env python3
"""Recrear fuentes críticas P15P desde el ZIP acumulativo P15O exacto."""
import argparse,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"engine.go":"9df6cca194293d81c8205dc05d7082b789c00688a3808dc685fd6e5d4b8d4333","main_windows.go":"bfd814ee5e3043a4fe2c5bb5195395f8bef56d19fb3a338fb56101ba5375fac1","full_install_test.go":"25fd08b4e79cb606a4a056548a66d6dcc46caf91a58f0b8bd4e8a96e4f7322df","p15p_test.go":"0e59542e8167f0e2181c9e3544dafc6220a15dc1fc3f9ad5cb29a3dc16ae7ea4","assets/overlay_manifest.json":"670eaf1a4c60220408fffedbdffeafaba81dccbc371dda75343e1bde31121da5"}
CHANGES=[[" P15OSHA string `json:\"p15o_sha256\"`"," P15OSHA string `json:\"p15o_sha256\"`\n P15P []Overlay `json:\"p15p\"`\n P15PSHA string `json:\"p15p_sha256\"`"],["&&p.P15OSHA==\"1aa0e5004c75e12fbf8b64d0b9f4e640ccd258ca2677f84a673fb665b3ceb0a8\",\"Inventario acumulativo\")","&&p.P15OSHA==\"1aa0e5004c75e12fbf8b64d0b9f4e640ccd258ca2677f84a673fb665b3ceb0a8\"&&len(p.P15P)==1&&p.P15PSHA==\"152869f17b3d119c471a6ce6016898dab70d60f6f2ea9c484d4d9013089a0d35\",\"Inventario acumulativo\")"],["final:=hashFile(f);must(final==p.P15OSHA,\"ISO P15O no coincide\")","must(hashFile(f)==p.P15OSHA,\"ISO P15O no coincide\");update(\"Ajustando bonificaciones y carteles P15P...\",91);applyOverlays(f,p.P15P);final:=hashFile(f);must(final==p.P15PSHA,\"ISO P15P no coincide\")"],["\"version\":\"RC13D-P15O experimental\"","\"version\":\"RC13D-P15P experimental\",\"p15o_sha256_verified\":p.P15OSHA,\"p15p_dlc_changes\":false"],["QA_P15O.json","QA_P15P.json"],["Disgaea 2 - Espanol (RC13D-P15O Experimental)","Disgaea 2 - Espanol (RC13D-P15P Experimental)"],["Completado. Candidata experimental P15O.","Completado. Candidata experimental P15P."]]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15o_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15o_zip.read_bytes())=="6d4f9a0fc259fc16a4e4ff0ce2e78afea2bfc4991a538b94d99a61364a1697c5","ZIP P15O exacto")
    need(not a.output.exists(),"directorio de salida nuevo")
    with zipfile.ZipFile(a.p15o_zip) as z:
        need(z.testzip() is None and len(z.namelist())==120,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15P.json").read_text())
    O,P=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"];b=(ROOT/"deltas"/n).read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15o_sha256"]==O and len(m["p15o"])==1,"cadena P15O")
    m.update(version="RC13D-P15P experimental",p15p=plan["overlays"],p15p_sha256=P)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40])
        e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15O",b"P15P")
    files["full_install_test.go"]=files["full_install_test.go"].replace(b"p.P15OSHA",b"p.P15PSHA")
    files["p15p_test.go"]=(ROOT/"p15p_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15P: 5/5 fuentes críticas verificadas")
if __name__=="__main__":main()
