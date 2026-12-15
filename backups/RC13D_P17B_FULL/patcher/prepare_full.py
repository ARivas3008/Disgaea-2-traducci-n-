#!/usr/bin/env python3
"""Recover complete P17B FULL payload from exact previous distribution ZIP and P15Z EXE."""
import argparse, pathlib, runpy, hashlib, json, tempfile, zipfile, shutil
ROWS=[[0,5,"fe96431e2881a3a3166163be46fc3977a78731814e441d775e07d7c2f7ed3aed",5799354,"fa8a2b08b266947a4697116d19687b6bcdd4799f663ac6347594ac24ea1903c6",5749521,5749729,"b4738a9a207d37552c70e11a6f891e63a6e084d030fb2b3c76e95a93e421eecc",5822476],[5,9,"3a43d79e4cc5d2db32f1282eb7c072a39bfd2f8c603b1f8b3a1fa7cd23b26c3d",5871400,"40eb8037be65dcc60db038e48114294d238cb1d45d6e7192fa8cc2f68049c000",5820616,5820824,"7b1515ae39c7c847a75c5b0da6255d0d7913f6a29034cd261eb6f192557bffbe",5894374],[9,13,"605abe5f19d02744ef2f17582e2e9009cc490afa513cb0bb9379de643e205fb8",5909417,"e79723e54547407edecb4b50f77f856593ad5336daf2bb78edc2e8653fe6fd2a",5858181,5858389,"e6d29cf68bbb5b93d167c183846a850035c78b7d58c70759b2e0537b0cb0bb0d",5932186],[13,17,"c93c1b70f8615afccf51e83ea17d99ba4c9a2952986f75d21aae1b22e181e52f",5955827,"d3fa9da439f9f5c6c909e31e7ccf96cc62fbff3f39ca526fbf79ef100628e18f",5904182,5904390,"4f2aa238f8e065199cca880fef89a194f3921431f6784d0d27a6e10e109894b1",5978709],[17,18,"c0fc7185c43fc1d7d307e4afe2f1b518ae95a2f4b5e21cd458b5950c6ec232b0",5997404,"2f5fd325e21d6b9ba97278ec215614928f0841e6b2e9aad0c06d8309059f4a3b",5945215,5945423,"2a36ebf850cd13256076ebb39160132bd4af70c6728ac9e233241703250d139b",6020166]]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p15z_exe",type=pathlib.Path)
    p.add_argument("p17b_zip",type=pathlib.Path)
    a=p.parse_args()
    if sha(a.p17b_zip.read_bytes())!="ab27b16e3b10b1a06d83e17f5fe09ff346250529e28764389e33ae3fccc9b677":raise ValueError("P17B ZIP incorrecto")
    here=pathlib.Path(__file__).resolve().parent
    old=runpy.run_path(str(here.parents[1]/"RC13D_P15Z"/"recover_from_exe.py"))
    dest=here/"assets"
    if dest.exists():raise ValueError("assets ya existe")
    with tempfile.TemporaryDirectory() as td:
        recovered=pathlib.Path(td)/"legacy"
        old["extract"](a.p15z_exe,recovered)
        legacy={f.name:sha(f.read_bytes()) for f in recovered.iterdir()}
        if len(legacy)!=73:raise ValueError("Inventario anterior incorrecto")
        dest.mkdir()
        try:
            with zipfile.ZipFile(a.p17b_zip) as z:
                for name in z.namelist():
                    path=pathlib.PurePosixPath(name)
                    if len(path.parts)==2 and path.parts[0]=="assets" and path.name not in (".",".."):
                        (dest/path.name).write_bytes(z.read(name))
            if sha((dest/"manifest.json").read_bytes())!="352c7700709b85f49db24afcdb642f970d9725af8d75a24387ccc035597807b1":raise ValueError("Manifiesto P17B incorrecto")
            for f in recovered.iterdir():
                out=dest/f.name
                if out.exists() and out.read_bytes()!=f.read_bytes():raise ValueError("Recurso comun distinto")
                if not out.exists():shutil.copyfile(f,out)
            variants=[]
            for i,last,orig,n,mid,midsz,fontsz,final,finalsz in ROWS:
                d=f"dlc_{i:02}.d2p.gz";ft=f"font_dlc_{i:02}.d2p.gz"
                variants.append(dict(first=i,last=last,original_sha=orig,original_size=n,delta=d,delta_sha=legacy[d],mid_sha=mid,mid_size=midsz,font=ft,font_sha=legacy[ft],font_output_size=fontsz,final_sha=final,final_size=finalsz))
            (dest/"dlc_manifest.json").write_text(json.dumps(dict(variants=variants,legacy_assets=legacy,param_sha="84f9786496dd920b45c68d8b09be96bfaa4886a768193ee38e6272319dbf60d6"),indent=2))
            if len(list(dest.iterdir()))!=88:raise ValueError("Inventario FULL incorrecto")
            prior=here.parents[1]/"RC13D_P17B_NPC"/"patcher"
            for name in ("engine.go","go.mod"):
                out=here/name
                if not out.exists():shutil.copyfile(prior/name,out)
            print("88 recursos preparados. El orden JSON puede variar; los SHA finales de juego y DLC no.")
        except BaseException:
            shutil.rmtree(dest);raise
if __name__=="__main__":main()
