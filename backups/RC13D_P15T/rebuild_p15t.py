#!/usr/bin/env python3
"""Recrear fuentes críticas P15T desde ZIP P15S exacto."""
import argparse,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"engine.go":"d0f6959c9f1cb6925582d24a34c95360d0ae72aee69ea4f92ceea9ecb8e5c520","main_windows.go":"d9017a199460f962b257c1fe1b87b53879a810042966897c2a8e7e1660423b62","full_install_test.go":"39ba98ef4e3ffb8faf3c71667427d4651e79d93532f1084ae99dcb2a579759ad","p15t_test.go":"1abec9f438e1695a9da681ac3b77a0f1a51a5e66246e3a7139a4a01574996b9e","assets/overlay_manifest.json":"2e4f1c89041e88953976ae0f54ef3d51c3deb786bd6bcd64c74f44d47a6792fb"}
CHANGES=[[" P15SSHA string `json:\"p15s_sha256\"`"," P15SSHA string `json:\"p15s_sha256\"`\n P15T []Overlay `json:\"p15t\"`\n P15TSHA string `json:\"p15t_sha256\"`"],["&&p.P15SSHA==\"de0ceb5348a3a29802328c1933ea4cb0ecab4e9f9a6c869b2e41f7bbea66f7d7\",\"Inventario acumulativo\")","&&p.P15SSHA==\"de0ceb5348a3a29802328c1933ea4cb0ecab4e9f9a6c869b2e41f7bbea66f7d7\"&&len(p.P15T)==2&&p.P15TSHA==\"d4bc1b8f446fdbecf7b6eb470547247dd33c4378977f22706c813aa4ae2fa200\",\"Inventario acumulativo\")"],["final:=hashFile(f);must(final==p.P15SSHA,\"ISO P15S no coincide\")","must(hashFile(f)==p.P15SSHA,\"ISO P15S no coincide\");update(\"Ajustando opciones P15T...\",95);applyOverlays(f,p.P15T);final:=hashFile(f);must(final==p.P15TSHA,\"ISO P15T no coincide\")"],["\"version\":\"RC13D-P15S experimental\"","\"version\":\"RC13D-P15T experimental\",\"p15s_sha256_verified\":p.P15SSHA,\"p15t_dlc_changes\":false"],["QA_P15S.json","QA_P15T.json"],["Disgaea 2 - Espanol (RC13D-P15S Experimental)","Disgaea 2 - Espanol (RC13D-P15T Experimental)"],["Completado. Candidata experimental P15S.","Completado. Candidata experimental P15T."]]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15s_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15s_zip.read_bytes())=="f0804c8c47a272a8f5459a49cf23020fe0cb5d0b98c60ae862264db11c7bb695","ZIP P15S exacto")
    need(not a.output.exists(),"directorio nuevo")
    with zipfile.ZipFile(a.p15s_zip) as z:
        need(z.testzip() is None and len(z.namelist())==148,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15T.json").read_text())
    S,T=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"];b=(ROOT/"deltas"/n).read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15s_sha256"]==S and len(m["p15s"])==2,"cadena P15S")
    m.update(version="RC13D-P15T experimental",p15t=plan["overlays"],p15t_sha256=T)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    for n in ("main_windows.go","full_install_test.go"):
        files[n]=files[n].replace(b"P15S",b"P15T")
    files["p15t_test.go"]=(ROOT/"p15t_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15T: 5/5 fuentes críticas verificadas")
if __name__=="__main__":main()
