#!/usr/bin/env python3
"""Preparar fuentes P15J desde el ZIP acumulativo exacto P15I."""
import argparse,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15i_zip",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15i_zip.read_bytes())=="4375910c39b74e8f4b665f2381dba8a7a01b8298caab3aa3dbe754bde59eaea3","ZIP P15I exacto")
    need(not a.output.exists(),"directorio nuevo requerido")
    with zipfile.ZipFile(a.p15i_zip) as z:
        need(z.testzip() is None and len(z.namelist())==82,"inventario ZIP")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15J.json").read_text())
    I,J=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for row in plan["overlays"]:
        n=row["delta"];d=(ROOT/"deltas"/n).read_bytes()
        need(sha(d)==row["delta_sha256"],"delta "+n)
        files["assets/"+n]=d
    m=json.loads(files["assets/overlay_manifest.json"])
    need(len(m["p14"])==26 and len(m["p15g"])==3 and len(m["p15h"])==2 and len(m["p15i"])==2 and m["p15i_sha256"]==I,"cadena P15I")
    m.update(version="RC13D-P15J experimental",p15j=plan["overlays"],p15j_sha256=J)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode();tick=chr(96)
    changes=[
      (' P15ISHA string '+tick+'json:"p15i_sha256"'+tick,' P15ISHA string '+tick+'json:"p15i_sha256"'+tick+'\n P15J []Overlay '+tick+'json:"p15j"'+tick+'\n P15JSHA string '+tick+'json:"p15j_sha256"'+tick),
      ('&&p.P15ISHA=="'+I+'","Inventario acumulativo")','&&p.P15ISHA=="'+I+'"&&len(p.P15J)==1&&p.P15JSHA=="'+J+'","Inventario acumulativo")'),
      ('final:=hashFile(f);must(final==p.P15ISHA,"ISO P15I no coincide")','must(hashFile(f)==p.P15ISHA,"ISO P15I no coincide");update("Ajustando encabezados P15J...",85);applyOverlays(f,p.P15J);final:=hashFile(f);must(final==p.P15JSHA,"ISO P15J no coincide")'),
      ('"version":"RC13D-P15I experimental"','"version":"RC13D-P15J experimental","p15i_sha256_verified":p.P15ISHA,"p15j_dlc_changes":false'),
      ('QA_P15I.json','QA_P15J.json'),
      ('Disgaea 2 - Espanol (RC13D-P15I Experimental)','Disgaea 2 - Espanol (RC13D-P15J Experimental)'),
      ('Completado. Candidata experimental P15I.','Completado. Candidata experimental P15J.')]
    for old,new in changes:
        need(e.count(old)==1,"preimagen "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15I",b"P15J")
    files["full_install_test.go"]=files["full_install_test.go"].replace(b"p.P15ISHA",b"p.P15JSHA")
    files["p15j_test.go"]=(ROOT/"p15j_test.go").read_bytes()
    pins={"engine.go":"eadbba6688f6fa1a746b930db1a58453ea5b49a74e8b9a1dadd5f0bb4c7ae0c3","main_windows.go":"c89c6ebf76a5f00e923296214f73e1932787a53b6baadc99ed2999c3f44c1de0","assets/overlay_manifest.json":"534cef2ec440e36147bffc9ec40f57b47c6290e632d8465c02951401b5efdf29","p15j_test.go":"663bd659851739e1252e9cda302d384cf944a90e2c818539f9f6c377c651a307","full_install_test.go":"57a5669d3ac40bce00086017b1ebfb30a00c8af14389b2a8a34a7462d0b1b531"}
    for n,h in pins.items():need(sha(files[n])==h,"SHA fuente "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and "\\" not in n,"ruta invalida")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("Fuentes criticas verificadas. Compilar GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags '-s -w -H windowsgui' .")
if __name__=="__main__":main()
