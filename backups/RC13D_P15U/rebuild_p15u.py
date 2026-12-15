#!/usr/bin/env python3
"""Reconstruir las fuentes criticas P15U desde el ZIP P15T exacto."""
import argparse, hashlib, json, pathlib, zipfile, gzip
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"engine.go":"79fe7c680df1f9aa1823a9dac1ad487acbe56a9c56d253471c66f485c6cee709","main_windows.go":"c21279170c051bcda3010d4ea97a63c3933fa313cf5b0fcae464e8a328f38769","full_install_test.go":"11f3e51c172d2e76bee920a5b6790f779f8b0ec0d1a935c80b0dd188ea5b57c1","p15u_test.go":"203744e414639faaebfe727bfe8b95607aa6330cb5783da5933ab654e99fdf4b","assets/overlay_manifest.json":"318f5fb69f80d1c7ce9967122fec3598f4c6e722bc5d37001bd2c0df08b561bd"}
CHANGES=[[" P15TSHA string `json:\"p15t_sha256\"`"," P15TSHA string `json:\"p15t_sha256\"`\n P15U []Overlay `json:\"p15u\"`\n P15USHA string `json:\"p15u_sha256\"`"],["&&p.P15TSHA==\"d4bc1b8f446fdbecf7b6eb470547247dd33c4378977f22706c813aa4ae2fa200\",\"Inventario acumulativo\")","&&p.P15TSHA==\"d4bc1b8f446fdbecf7b6eb470547247dd33c4378977f22706c813aa4ae2fa200\"&&len(p.P15U)==3&&p.P15USHA==\"e259e31ab9561102168dd0684f38937e50d6aa0f5d331c051a52db7948aa9e4a\",\"Inventario acumulativo\")"],["final:=hashFile(f);must(final==p.P15TSHA,\"ISO P15T no coincide\")","must(hashFile(f)==p.P15TSHA,\"ISO P15T no coincide\");update(\"Corrigiendo denominaciones NPC P15U...\",96);applyOverlays(f,p.P15U);final:=hashFile(f);must(final==p.P15USHA,\"ISO P15U no coincide\")"],["\"version\":\"RC13D-P15T experimental\"","\"version\":\"RC13D-P15U experimental\",\"p15t_sha256_verified\":p.P15TSHA,\"p15u_dlc_changes\":false"],["QA_P15T.json","QA_P15U.json"],["Disgaea 2 - Espanol (RC13D-P15T Experimental)","Disgaea 2 - Espanol (RC13D-P15U Experimental)"],["Completado. Candidata experimental P15T.","Completado. Candidata experimental P15U."]]
def sha(b): return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15t_zip",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15t_zip.read_bytes())=="49f66dde2b4d2961459988ddeb513bc5bcfa225078435b40c2e34e78a5875a3a","ZIP P15T exacto")
    need(not a.output.exists(),"directorio nuevo")
    with zipfile.ZipFile(a.p15t_zip) as z:
        need(z.testzip() is None and len(z.namelist())==155,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    raw=ROOT/"PLAN_P15U.json"
    plan=json.loads(raw.read_text() if raw.exists() else gzip.decompress((ROOT/"PLAN_P15U.json.gz").read_bytes()))
    T,U=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"]
        path=ROOT/"deltas"/n
        if not path.exists(): path=ROOT/"assets"/n
        b=path.read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15t_sha256"]==T and len(m["p15t"])==2,"cadena P15T")
    m.update(version="RC13D-P15U experimental",p15u=plan["overlays"],p15u_sha256=U)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40])
        e=e.replace(old,new)
    files["engine.go"]=e.encode()
    for n in ("main_windows.go","full_install_test.go"):
        files[n]=files[n].replace(b"P15T",b"P15U")
    p=ROOT/"p15u_test.go"
    files["p15u_test.go"]=p.read_bytes() if p.exists() else gzip.decompress((ROOT/"p15u_test.go.gz").read_bytes())
    for n,h in PINS.items(): need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(d)
    print("P15U: 5/5 fuentes criticas verificadas")
if __name__=="__main__": main()
