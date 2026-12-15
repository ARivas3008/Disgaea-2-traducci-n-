#!/usr/bin/env python3
"""Reconstruye fuentes críticas P15V desde el ZIP P15U auténtico."""
import argparse,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={'engine.go': '8a5e9cc4fa8140f3a9b649741d8d87d5fb569fd2f590ccbdb1234245920b7192', 'main_windows.go': 'b3bfc0206966efa792a2c9f0ded91aac223ee03f1a20c0d524c908e49a6ea89d', 'full_install_test.go': 'c581142a30823a995877d2e0291969418c11fcef0eebd949ea659f51f50acb2e', 'p15v_test.go': 'c6104b666634415678e56dfe492e50e5f8997b6b7c8d2619120f83e8c2651d60', 'assets/overlay_manifest.json': '9780775d1b2e01431d840684897f2616ecc8cf93bd0756dc24f46f1feb83c6ea'}
CHANGES=[(' P15USHA string `json:"p15u_sha256"`', ' P15USHA string `json:"p15u_sha256"`\n P15V []Overlay `json:"p15v"`\n P15VSHA string `json:"p15v_sha256"`'), ('&&p.P15USHA=="e259e31ab9561102168dd0684f38937e50d6aa0f5d331c051a52db7948aa9e4a","Inventario acumulativo")', '&&p.P15USHA=="e259e31ab9561102168dd0684f38937e50d6aa0f5d331c051a52db7948aa9e4a"&&len(p.P15V)==1&&p.P15VSHA=="6747f00ebeb41449669f350ad2641ec0ad1d1fddfcfa93dac38e19295a810f13","Inventario acumulativo")'), ('final:=hashFile(f);must(final==p.P15USHA,"ISO P15U no coincide")', 'must(hashFile(f)==p.P15USHA,"ISO P15U no coincide");update("Ajustando carteles de personaje P15V...",97);applyOverlays(f,p.P15V);final:=hashFile(f);must(final==p.P15VSHA,"ISO P15V no coincide")'), ('"version":"RC13D-P15U experimental"', '"version":"RC13D-P15V experimental","p15u_sha256_verified":p.P15USHA,"p15v_dlc_changes":false'), ('QA_P15U.json', 'QA_P15V.json'), ('Disgaea 2 - Espanol (RC13D-P15U Experimental)', 'Disgaea 2 - Espanol (RC13D-P15V Experimental)'), ('Completado. Candidata experimental P15U.', 'Completado. Candidata experimental P15V.')]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15u_zip",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15u_zip.read_bytes())=="96ef79566ec96bbd50c61de2f877883c704041411090010685350d7afa578861","ZIP P15U exacto")
    need(not a.output.exists(),"directorio nuevo")
    with zipfile.ZipFile(a.p15u_zip) as z:
        need(z.testzip() is None and len(z.namelist())==164,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15V.json").read_text())
    for r in plan["overlays"]:
        n=r["delta"];path=ROOT/"deltas"/n
        if not path.exists():path=ROOT/"assets"/n
        b=path.read_bytes();need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15u_sha256"]==plan["source_iso_sha256"] and len(m["p15u"])==3,"cadena P15U")
    m.update(version=plan["version"],p15v=plan["overlays"],p15v_sha256=plan["target_iso_sha256"])
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    for n in ("main_windows.go","full_install_test.go"):
        files[n]=files[n].replace(b"P15U",b"P15V")
    files["p15v_test.go"]=(ROOT/"p15v_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15V: 5/5 fuentes críticas verificadas")
if __name__=="__main__":main()
