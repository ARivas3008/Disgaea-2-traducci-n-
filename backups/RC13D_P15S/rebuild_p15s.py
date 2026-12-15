#!/usr/bin/env python3
"""Recrear cinco inputs críticos P15S desde ZIP P15R. Variante de publicación gzip."""
import argparse,hashlib,json,pathlib,zipfile,gzip
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"engine.go":"557b0c7cad0dad7cf89d8f7f2cfe085ce21e4fd0c73836a0f955b14a1ba38745","main_windows.go":"0d1eeb0bd9e26e242f3c89e6841ff54ce59a9c3133263b8a62ab2406ba16d78e","full_install_test.go":"b7604d2885f839c42bee99b7b7577a3926220539fa278f78ee462d051b53ee6f","p15s_test.go":"1b74aed6051cc49ee5d8f1a56aaa4e4299ff176a2a6908eb575cf13e9d3210f8","assets/overlay_manifest.json":"0541f0d436feb7e47222e05d40453a1e3545ed7309668a7bea53b7a2c928d132"}
CHANGES=[[" P15RSHA string `json:\"p15r_sha256\"`"," P15RSHA string `json:\"p15r_sha256\"`\n P15S []Overlay `json:\"p15s\"`\n P15SSHA string `json:\"p15s_sha256\"`"],["&&p.P15RSHA==\"6ec83a5c1966691baaa6e78a050f1821c5d286caf89b7775bf2f9f4875f1de1c\",\"Inventario acumulativo\")","&&p.P15RSHA==\"6ec83a5c1966691baaa6e78a050f1821c5d286caf89b7775bf2f9f4875f1de1c\"&&len(p.P15S)==2&&p.P15SSHA==\"de0ceb5348a3a29802328c1933ea4cb0ecab4e9f9a6c869b2e41f7bbea66f7d7\",\"Inventario acumulativo\")"],["final:=hashFile(f);must(final==p.P15RSHA,\"ISO P15R no coincide\")","must(hashFile(f)==p.P15RSHA,\"ISO P15R no coincide\");update(\"Ajustando avisos laterales P15S...\",94);applyOverlays(f,p.P15S);final:=hashFile(f);must(final==p.P15SSHA,\"ISO P15S no coincide\")"],["\"version\":\"RC13D-P15R experimental\"","\"version\":\"RC13D-P15S experimental\",\"p15r_sha256_verified\":p.P15RSHA,\"p15s_dlc_changes\":false"],["QA_P15R.json","QA_P15S.json"],["Disgaea 2 - Espanol (RC13D-P15R Experimental)","Disgaea 2 - Espanol (RC13D-P15S Experimental)"],["Completado. Candidata experimental P15R.","Completado. Candidata experimental P15S."]]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15r_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15r_zip.read_bytes())=="8bdc86563182d143ae282903391d6e60c6d5e833c62f8752f0b694b27c86fa52","ZIP P15R exacto")
    need(not a.output.exists(),"directorio nuevo")
    with zipfile.ZipFile(a.p15r_zip) as z:
        need(z.testzip() is None and len(z.namelist())==139,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15S.json").read_text())
    R,S=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"];b=(ROOT/"deltas"/n).read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15r_sha256"]==R and len(m["p15r"])==1,"cadena P15R")
    m.update(version="RC13D-P15S experimental",p15s=plan["overlays"],p15s_sha256=S)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    for n in ("main_windows.go","full_install_test.go"):
        files[n]=files[n].replace(b"P15R",b"P15S")
    files["p15s_test.go"]=gzip.decompress((ROOT/"p15s_test.go.gz").read_bytes())
    for n,h in PINS.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15S: 5/5 fuentes críticas verificadas")
if __name__=="__main__":main()
