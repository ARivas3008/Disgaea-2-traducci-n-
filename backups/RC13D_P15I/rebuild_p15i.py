#!/usr/bin/env python3
"""Reconstruct P15I build-critical source from the exact P15H ZIP."""
import argparse,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
H="9f224fe8c0c501b2b10b15a11769b7828f4535cf5a2794c824ab803150e09c1d"
I="9c06c96e0c4afba907d710833222ac8eb5be2148f3b9ea7a229c93e57df1b5bb"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15h_zip",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15h_zip.read_bytes())=="a6e75ff05d33f20acd1b0c0bd64d17cfb37aba1782702f1338bd362715364487","exact P15H ZIP")
    need(not a.output.exists(),"new output directory")
    with zipfile.ZipFile(a.p15h_zip) as z:
        need(z.testzip() is None and len(z.namelist())==77,"ZIP inventory")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15I.json").read_text())
    for row in plan["overlays"]:
        n=row["delta"];d=(ROOT/"deltas"/n).read_bytes()
        need(sha(d)==row["delta_sha256"],"delta SHA "+n)
        files["assets/"+n]=d
    m=json.loads(files["assets/overlay_manifest.json"])
    need(len(m["p14"])==26 and len(m["p15g"])==3 and len(m["p15h"])==2 and m["p15h_sha256"]==H,"P15H chain")
    m.update(version="RC13D-P15I experimental",p15i=plan["overlays"],p15i_sha256=I)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode()
    tick=chr(96)
    changes=[
      (' P15HSHA string '+tick+'json:"p15h_sha256"'+tick,' P15HSHA string '+tick+'json:"p15h_sha256"'+tick+'\n P15I []Overlay '+tick+'json:"p15i"'+tick+'\n P15ISHA string '+tick+'json:"p15i_sha256"'+tick),
      ('&&p.P15HSHA=="'+H+'","Inventario acumulativo")','&&p.P15HSHA=="'+H+'"&&len(p.P15I)==2&&p.P15ISHA=="'+I+'","Inventario acumulativo")'),
      ('final:=hashFile(f);must(final==p.P15HSHA,"ISO P15H no coincide")','must(hashFile(f)==p.P15HSHA,"ISO P15H no coincide");update("Restaurando alcance completo y separando combo...",84);applyOverlays(f,p.P15I);final:=hashFile(f);must(final==p.P15ISHA,"ISO P15I no coincide")'),
      ('"version":"RC13D-P15H experimental"','"version":"RC13D-P15I experimental","p15h_sha256_verified":p.P15HSHA,"p15i_dlc_changes":false'),
      ('QA_P15H.json','QA_P15I.json'),
      ('Disgaea 2 - Espanol (RC13D-P15H Experimental)','Disgaea 2 - Espanol (RC13D-P15I Experimental)'),
      ('Completado. Candidata experimental P15H.','Completado. Candidata experimental P15I.')]
    for old,new in changes:
        need(e.count(old)==1,"source preimage "+old[:40])
        e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15H",b"P15I")
    files["full_install_test.go"]=files["full_install_test.go"].replace(b"p.P15HSHA",b"p.P15ISHA")
    files["p15i_test.go"]=(ROOT/"p15i_test.go").read_bytes()
    pins={"engine.go":"c2af769b55f67b748331e548e700bb56c7b40595965c64dfcd480716d8169fc8","main_windows.go":"e31a91f1cd3cf41025ce37bd33199889a4ad6eb701c6385a7c2674fed9718f0f","assets/overlay_manifest.json":"8bcdccebb18621e7329cfca6d7321a695bc518e3fabc49663e39281dc0563db2","p15i_test.go":"718eac055328a7518a6fe953015d17836a2f94921f728ae02c3ba46e37e2ee6e","full_install_test.go":"50bed0c2276c14a200feb00536412588ac4f3b21fa7bcb65e53c20c9a830bb72"}
    for n,h in pins.items():need(sha(files[n])==h,"source SHA "+n)
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        p=pathlib.PurePosixPath(n)
        need(not p.is_absolute() and ".." not in p.parts and "\\" not in n,"unsafe path")
        out=a.output/n;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15I sources verified. Compile with GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags '-s -w -H windowsgui' .")
if __name__=="__main__":main()
