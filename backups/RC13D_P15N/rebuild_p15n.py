#!/usr/bin/env python3
"""Recrear fuentes críticas P15N desde el ZIP acumulativo P15M exacto."""
import argparse,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"engine.go":"1d070b1f70f5566f8e1c3c2da7fe193cea609fa08723089b7255862dc237e238","main_windows.go":"0352b5633fbf8d0254428c63646306a060eff94f9d57ddc8adc42bf14fe4eab0","full_install_test.go":"2455925f9068177fe976b682044ee3787c82da79967cf23aef2d345272f0d8ff","p15n_test.go":"4053d2e97325baf27456ae0d9fcbfb567c10404694a181b84ec7770b9c14f091","assets/overlay_manifest.json":"acfc4517350113a133c4b2582fb6566644f1cca90681a3d07d2ab084c439f975"}
CHANGES=[[" P15MSHA string `json:\"p15m_sha256\"`"," P15MSHA string `json:\"p15m_sha256\"`\n P15N []Overlay `json:\"p15n\"`\n P15NSHA string `json:\"p15n_sha256\"`"],["&&p.P15MSHA==\"97de8b679cba7cec4a0f8b666d205d631f209dd6afadd3eff3caade14e033cd0\",\"Inventario acumulativo\")","&&p.P15MSHA==\"97de8b679cba7cec4a0f8b666d205d631f209dd6afadd3eff3caade14e033cd0\"&&len(p.P15N)==2&&p.P15NSHA==\"17bcb4e90fc230ad3d98b5a0f060519174ac4b29783fd15aa22212620abffb91\",\"Inventario acumulativo\")"],["final:=hashFile(f);must(final==p.P15MSHA,\"ISO P15M no coincide\")","must(hashFile(f)==p.P15MSHA,\"ISO P15M no coincide\");update(\"Ajustando avisos de objetos P15N...\",89);applyOverlays(f,p.P15N);final:=hashFile(f);must(final==p.P15NSHA,\"ISO P15N no coincide\")"],["\"version\":\"RC13D-P15M experimental\"","\"version\":\"RC13D-P15N experimental\",\"p15m_sha256_verified\":p.P15MSHA,\"p15n_dlc_changes\":false"],["QA_P15M.json","QA_P15N.json"],["Disgaea 2 - Espanol (RC13D-P15M Experimental)","Disgaea 2 - Espanol (RC13D-P15N Experimental)"],["Completado. Candidata experimental P15M.","Completado. Candidata experimental P15N."]]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15m_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15m_zip.read_bytes())=="f162bfadc4b9bb231cbee3e4c9490126a92d33994aef9fcb47061b2d0eb0fd9a","ZIP P15M exacto")
    need(not a.output.exists(),"directorio de salida nuevo")
    with zipfile.ZipFile(a.p15m_zip) as z:
        need(z.testzip() is None and len(z.namelist())==107,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15N.json").read_text())
    M,N=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for r in plan["overlays"]:
        n=r["delta"];b=(ROOT/"deltas"/n).read_bytes()
        need(sha(b)==r["delta_sha256"],"delta "+n)
        files["assets/"+n]=b
    m=json.loads(files["assets/overlay_manifest.json"])
    need(m["p15m_sha256"]==M and len(m["p15m"])==1,"cadena P15M")
    m.update(version="RC13D-P15N experimental",p15n=plan["overlays"],p15n_sha256=N)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    for old,new in CHANGES:
        need(e.count(old)==1,"preimagen "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15M",b"P15N")
    files["full_install_test.go"]=files["full_install_test.go"].replace(b"p.P15MSHA",b"p.P15NSHA")
    files["p15n_test.go"]=(ROOT/"p15n_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"ruta insegura")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15N: 5/5 fuentes críticas verificadas")
if __name__=="__main__":main()
