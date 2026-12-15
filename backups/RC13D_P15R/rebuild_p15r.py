#!/usr/bin/env python3
"""Recrear fuentes críticas P15R desde el respaldo P15Q exacto."""
import argparse,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"engine.go":"a0e439f72b6e545c332ed4888f41a0a97464873215a97aab1e36cd34f919ecf8","main_windows.go":"b3b8e7f085539de703860eaf9101ee68073ecdc35ff2d10d2a7fcd21cea2f786","full_install_test.go":"07bb4befc0e6ee0b3992441358c3222562bfeab9fd2d2c74161fd054f7a585a9","p15r_test.go":"b7e0523a34cd72516b255648e7c45fb1b4669b8ff7af9614f3d8f78d04ea8660","assets/overlay_manifest.json":"fb720fb6854dbb15eb378e2acdafebc776895e4cd71ebcc5613a2b8cf0e55b21"}
CHANGES=[[" P15QSHA string `json:\"p15q_sha256\"`"," P15QSHA string `json:\"p15q_sha256\"`\n P15R []Overlay `json:\"p15r\"`\n P15RSHA string `json:\"p15r_sha256\"`"],["&&p.P15QSHA==\"1cdb5ca061443db0c90dcde0ade126f6a6eb888a9df9aeacd2cddcc1482ffc3d\",\"Inventario acumulativo\")","&&p.P15QSHA==\"1cdb5ca061443db0c90dcde0ade126f6a6eb888a9df9aeacd2cddcc1482ffc3d\"&&len(p.P15R)==1&&p.P15RSHA==\"6ec83a5c1966691baaa6e78a050f1821c5d286caf89b7775bf2f9f4875f1de1c\",\"Inventario acumulativo\")"],["final:=hashFile(f);must(final==p.P15QSHA,\"ISO P15Q no coincide\")","must(hashFile(f)==p.P15QSHA,\"ISO P15Q no coincide\");update(\"Ajustando carteles y areas P15R...\",93);applyOverlays(f,p.P15R);final:=hashFile(f);must(final==p.P15RSHA,\"ISO P15R no coincide\")"],["\"version\":\"RC13D-P15Q experimental\"","\"version\":\"RC13D-P15R experimental\",\"p15q_sha256_verified\":p.P15QSHA,\"p15r_dlc_changes\":false"],["QA_P15Q.json","QA_P15R.json"],["Disgaea 2 - Espanol (RC13D-P15Q Experimental)","Disgaea 2 - Espanol (RC13D-P15R Experimental)"],["Completado. Candidata experimental P15Q.","Completado. Candidata experimental P15R."]]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15q_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15q_zip.read_bytes())=="779b2f368bf90cc0ae8499d8acdac64966cfbf60c123934c4fc78b2e277e4903","ZIP P15Q exacto")
    need(not a.output.exists(),"directorio de salida nuevo")
    with zipfile.ZipFile(a.p15q_zip) as z:
        need(z.testzip() is None and len(z.namelist())==132,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15R.json").read_text())
    Q,R=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"];b=(ROOT/"deltas"/n).read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15q_sha256"]==Q and len(m["p15q"])==1,"cadena P15Q")
    m.update(version="RC13D-P15R experimental",p15r=plan["overlays"],p15r_sha256=R)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    for n in ("main_windows.go","full_install_test.go"):
        files[n]=files[n].replace(b"P15Q",b"P15R")
    files["p15r_test.go"]=(ROOT/"p15r_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15R: 5/5 fuentes críticas verificadas")
if __name__=="__main__":main()
