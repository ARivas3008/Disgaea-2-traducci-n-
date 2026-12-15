#!/usr/bin/env python3
"""Recrear los inputs críticos de P15M desde el respaldo P15L exacto."""
import argparse, hashlib, json, pathlib, zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={'engine.go': 'c69e956e98c37948b165327614f4c3bf4f957cd76ec4a587b3c5016f0136c6ae', 'main_windows.go': '449bc4facb3ea27bd13a23dbe817ebcaaf80aa8c552fc5daa6771a216f30d7f2', 'full_install_test.go': '6c46e43877c73edf1843f647126c891727d998379d27b5989d32904ecd18235a', 'p15m_test.go': 'fadc4143e03f5b08de1111a6a4f921486a75638d2b10f15c1759987fd753b9ad', 'assets/overlay_manifest.json': 'e4d162b91fdd3bf52eb1cddbe1cd9ee3b11a04079e1c845c64265290098a4a92'}
CHANGES=[(' P15LSHA string `json:"p15l_sha256"`', ' P15LSHA string `json:"p15l_sha256"`\n P15M []Overlay `json:"p15m"`\n P15MSHA string `json:"p15m_sha256"`'), ('&&p.P15LSHA=="0016dc08ceacfe16597a12187a3d3f707e9612ab381951b83e29ef206e994d25","Inventario acumulativo")', '&&p.P15LSHA=="0016dc08ceacfe16597a12187a3d3f707e9612ab381951b83e29ef206e994d25"&&len(p.P15M)==1&&p.P15MSHA=="97de8b679cba7cec4a0f8b666d205d631f209dd6afadd3eff3caade14e033cd0","Inventario acumulativo")'), ('final:=hashFile(f);must(final==p.P15LSHA,"ISO P15L no coincide")', 'must(hashFile(f)==p.P15LSHA,"ISO P15L no coincide");update("Ajustando carteles informativos P15M...",88);applyOverlays(f,p.P15M);final:=hashFile(f);must(final==p.P15MSHA,"ISO P15M no coincide")'), ('"version":"RC13D-P15L experimental"', '"version":"RC13D-P15M experimental","p15l_sha256_verified":p.P15LSHA,"p15m_dlc_changes":false'), ('QA_P15L.json', 'QA_P15M.json'), ('Disgaea 2 - Espanol (RC13D-P15L Experimental)', 'Disgaea 2 - Espanol (RC13D-P15M Experimental)'), ('Completado. Candidata experimental P15L.', 'Completado. Candidata experimental P15M.')]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15l_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15l_zip.read_bytes())=="712f2ff299907646b83daf7bd3bd5b1033188d669b60fd36bff0c50972cd3fea","ZIP P15L exacto")
    need(not a.output.exists(),"directorio de salida nuevo")
    with zipfile.ZipFile(a.p15l_zip) as z:
        need(z.testzip() is None and len(z.namelist())==100,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15M.json").read_text())
    L,M=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"];b=(ROOT/"deltas"/n).read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15l_sha256"]==L and len(m["p15l"])==1,"cadena P15L")
    m.update(version="RC13D-P15M experimental",p15m=plan["overlays"],p15m_sha256=M)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40])
        e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15L",b"P15M")
    files["full_install_test.go"]=files["full_install_test.go"].replace(b"p.P15LSHA",b"p.P15MSHA")
    files["p15m_test.go"]=(ROOT/"p15m_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15M: 5/5 inputs críticos reproducidos con SHA exacto.")
if __name__=="__main__":main()
