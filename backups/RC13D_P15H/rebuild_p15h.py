#!/usr/bin/env python3
"""Rebuild P15H engine and deltas from the exact cumulative P15G source ZIP.
Developer preparation, not an incremental game patcher.
"""
import argparse, hashlib, json, pathlib, zipfile
ROOT=pathlib.Path(__file__).resolve().parent
G="d594a7c2425874f00d82b18702063d370ef5ce0bea731592219a483bf91ff3c9"
H="9f224fe8c0c501b2b10b15a11769b7828f4535cf5a2794c824ab803150e09c1d"
ZIP_SHA="83752e47d1fa1ef2a0970921457fe5ffe76168b7d0437a543a5c7fd86e0f505c"
def need(x,msg):
    if not x: raise ValueError(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15g_zip",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15g_zip.read_bytes())==ZIP_SHA,"P15G exact archive required")
    need(not a.output.exists(),"new output directory required")
    plan=json.loads((ROOT/"PLAN_P15H.json").read_text())
    with zipfile.ZipFile(a.p15g_zip) as z:
        need(z.testzip() is None and len(z.namelist())==70,"archive inventory")
        files={n:z.read(n) for n in z.namelist()}
    for row in plan["overlays"]:
        n=row["delta"];d=(ROOT/"deltas"/n).read_bytes()
        need(sha(d)==row["delta_sha256"],"delta SHA "+n)
        files["assets/"+n]=d
    m=json.loads(files["assets/overlay_manifest.json"])
    need(len(m["p14"])==26 and len(m["p15g"])==3,"historical chain")
    m.update(p15h=plan["overlays"],p15g_sha256=G,p15h_sha256=H)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    changes=[
      (' P15G []Overlay '+chr(96)+'json:"p15g"'+chr(96)+'\n',
       ' P15G []Overlay '+chr(96)+'json:"p15g"'+chr(96)+'\n P15H []Overlay '+chr(96)+'json:"p15h"'+chr(96)+'\n P15GSHA string '+chr(96)+'json:"p15g_sha256"'+chr(96)+'\n P15HSHA string '+chr(96)+'json:"p15h_sha256"'+chr(96)+'\n'),
      ('&&len(p.P14)==26&&len(p.P15G)==3,"Inventario acumulativo")',
       '&&len(p.P14)==26&&len(p.P15G)==3&&len(p.P15H)==2&&p.P15GSHA=="'+G+'"&&p.P15HSHA=="'+H+'","Inventario acumulativo")'),
      ('update("Integrando correcciones P15G...",83);applyOverlays(f,p.P15G);final:=hashFile(f)',
       'update("Integrando correcciones P15G...",80);applyOverlays(f,p.P15G);must(hashFile(f)==p.P15GSHA,"ISO P15G exacta requerida");update("Alineando Registros y categorias P15H...",83);applyOverlays(f,p.P15H);final:=hashFile(f);must(final==p.P15HSHA,"ISO P15H no coincide")'),
      ('q:=map[string]any{"version":"RC13D-P15G experimental"',
       'q:=map[string]any{"version":"RC13D-P15H experimental","p15g_sha256_verified":p.P15GSHA,"p15h_dlc_changes":false'),
      ('QA_P15G.json','QA_P15H.json'),
      ('Disgaea 2 - Espanol (RC13D-P15G Experimental)','Disgaea 2 - Espanol (RC13D-P15H Experimental)'),
      ('Completado. Candidata experimental P15G.','Completado. Candidata experimental P15H.')]
    for old,new in changes:
        need(e.count(old)==1,"engine preimage "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15G",b"P15H")
    for n,h in {"engine.go":"e873908f57b2b5d28aa3f6599fadbc0b666c2debacb7a4c86456f2c71c341560","main_windows.go":"d87630ef9858c1b30b39bccdac4592853ca29ad2b09580689ad3f56600cfc874","assets/overlay_manifest.json":"911676fc90d1a2817d37beca05dd99430aacf5b551320b7bdc53885d8c40a1bb"}.items():
        need(sha(files[n])==h,"reconstructed source mismatch "+n)
    for n in ("p15h_test.go","full_install_test.go"):
        files[n]=(ROOT/n).read_bytes()
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(data)+"  "+name+"\n" for name,data in sorted(files.items())).encode()
    a.output.mkdir()
    for n,data in files.items():
        name=pathlib.PurePosixPath(n)
        need(not name.is_absolute() and ".." not in name.parts and "\\" not in n,"unsafe path")
        path=a.output/n;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    print("P15H exact build-critical sources and both deltas recovered.")
    print('Build: GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w -H windowsgui" .')
if __name__=="__main__":main()
