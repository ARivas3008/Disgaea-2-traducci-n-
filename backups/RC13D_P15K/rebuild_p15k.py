#!/usr/bin/env python3
"""Reconstruct exact P15K build-critical inputs from cumulative P15J."""
import argparse, hashlib, json, pathlib, zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PINS={'engine.go': '113d3e32005c9a0aaef6127f20561b3f120d737ecea0dff2b5c8077707fbd66c', 'main_windows.go': 'e67d64bdea4322d8421be15aff70bd2912042af27f68539a7275fe27a91df3d9', 'assets/overlay_manifest.json': 'be01e6c533412d7798e57ca809a8d1ed750ecc85bb6ab1833ba5eab2397d590e', 'full_install_test.go': 'f07b85c4a38e29302eb7d6c1a81c4e3ea4ec926c5670137e145c52a89d34dab3', 'p15k_test.go': '94e4348e89e2186e1d7cf32077f6e948fe05afcf04917d17a92325a9a1061011'}
def sha(data):return hashlib.sha256(data).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15j_zip",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    need(sha(a.p15j_zip.read_bytes())=="f670594b48fd61f76805a4abcecf29c8211b03a625bbf839b6513696b1c6a59c","exact P15J ZIP")
    need(not a.output.exists(),"new output directory")
    with zipfile.ZipFile(a.p15j_zip) as z:
        need(z.testzip() is None and len(z.namelist())==86,"ZIP inventory")
        files={n:z.read(n) for n in z.namelist()}
    plan=json.loads((ROOT/"PLAN_P15K.json").read_text())
    J,K=plan["source_iso_sha256"],plan["target_iso_sha256"]
    for row in plan["overlays"]:
        n=row["delta"];d=(ROOT/"deltas"/n).read_bytes()
        need(sha(d)==row["delta_sha256"],"delta "+n)
        files["assets/"+n]=d
    m=json.loads(files["assets/overlay_manifest.json"])
    need(len(m["p14"])==26 and len(m["p15g"])==3 and len(m["p15h"])==2 and len(m["p15i"])==2 and len(m["p15j"])==1 and m["p15j_sha256"]==J,"P15J chain")
    m.update(version="RC13D-P15K experimental",p15k=plan["overlays"],p15k_sha256=K)
    files["assets/overlay_manifest.json"]=(json.dumps(m,indent=2)+"\n").encode()
    e=files["engine.go"].decode();tick=chr(96)
    changes=[
      (' P15JSHA string '+tick+'json:"p15j_sha256"'+tick,' P15JSHA string '+tick+'json:"p15j_sha256"'+tick+'\n P15K []Overlay '+tick+'json:"p15k"'+tick+'\n P15KSHA string '+tick+'json:"p15k_sha256"'+tick),
      ('&&p.P15JSHA=="'+J+'","Inventario acumulativo")','&&p.P15JSHA=="'+J+'"&&len(p.P15K)==2&&p.P15KSHA=="'+K+'","Inventario acumulativo")'),
      ('final:=hashFile(f);must(final==p.P15JSHA,"ISO P15J no coincide")','must(hashFile(f)==p.P15JSHA,"ISO P15J no coincide");update("Ajustando bloque de musica P15K...",86);applyOverlays(f,p.P15K);final:=hashFile(f);must(final==p.P15KSHA,"ISO P15K no coincide")'),
      ('"version":"RC13D-P15J experimental"','"version":"RC13D-P15K experimental","p15j_sha256_verified":p.P15JSHA,"p15k_dlc_changes":false'),
      ('QA_P15J.json','QA_P15K.json'),
      ('Disgaea 2 - Espanol (RC13D-P15J Experimental)','Disgaea 2 - Espanol (RC13D-P15K Experimental)'),
      ('Completado. Candidata experimental P15J.','Completado. Candidata experimental P15K.')]
    for old,new in changes:
        need(e.count(old)==1,"source preimage "+old[:40]);e=e.replace(old,new)
    files["engine.go"]=e.encode()
    files["main_windows.go"]=files["main_windows.go"].replace(b"P15J",b"P15K")
    files["full_install_test.go"]=files["full_install_test.go"].replace(b"p.P15JSHA",b"p.P15KSHA")
    files["p15k_test.go"]=(ROOT/"p15k_test.go").read_bytes()
    for n,h in PINS.items():need(sha(files[n])==h,"source SHA "+n)
    # Generate fresh manifest; these are build inputs, not the historical ZIP.
    files.pop("SHA256SUMS.txt",None)
    files["SHA256SUMS.txt"]="".join(sha(d)+"  "+n+"\n" for n,d in sorted(files.items())).encode()
    a.output.mkdir()
    for n,d in files.items():
        rel=pathlib.PurePosixPath(n)
        need(not rel.is_absolute() and ".." not in rel.parts and chr(92) not in n,"unsafe path")
        out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(d)
    print("P15K build-critical SHA verified.")
if __name__=="__main__":main()
