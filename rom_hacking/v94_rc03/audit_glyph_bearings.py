#!/usr/bin/env python3
"""Read-only FontB glyph geometry audit; no ROM writes or inferred renderer offsets."""
import argparse, base64, hashlib, json, pathlib, string, struct, zlib
from probe_doublebyte import index, member_ranges

HERE = pathlib.Path(__file__).resolve().parent
RECIPE = HERE.parents[1] / "tools/font/v91_p02/font_recipe.json"

def bounds(pixels):
    xs = [x for y in range(14) for x in range(14) if pixels[y*14+x]]
    return dict(ink_left=min(xs), ink_right=13-max(xs), ink_width=max(xs)-min(xs)+1,
                occupied_pixels=len(xs)) if xs else dict(ink_left=None, ink_right=None,
                ink_width=0, occupied_pixels=0)

def recipe_rows():
    r=json.loads(RECIPE.read_text())
    raw=zlib.decompress(base64.b64decode(r["tiles_zlib_base64"],validate=True))
    if len(raw)!=42*98 or len(r["characters"])!=42: raise ValueError("Recipe size")
    rows=[]
    for i,c in enumerate(r["characters"]):
        pix=[(b>>s)&15 for b in raw[i*98:(i+1)*98] for s in (0,4)]
        m=int(r["metrics"][i],16)
        rows.append(dict(character=c,code=r["codes"][i],glyph=r["first_glyph"]+i,
                         metric=m,metric_low=m&255,modeled_advance=15-(m>>8),**bounds(pix)))
    return rows

def audit_start(data):
    m=member_ranges(data)
    fnt=data[slice(*m["fontB.fnt"])]
    ftd=data[slice(*m["fontB.ftd"])]
    chars={}
    for i,c in enumerate(string.printable[:95]):
        if 32<=ord(c)<=126:
            trail=0x5c+i
            chars[c]=bytes((0xf0,trail+(trail>=0x7f)))
    chars.update({c:bytes((0xf0,0x40+i)) for i,c in enumerate("áéíóúÁÉÍÓÚñÑüÜäàìùāō")})
    chars.update({c:bytes((0xf0,0x54+i)) for i,c in enumerate("¡¿«»º—·–")})
    atlas={}
    for name,(start,end) in m.items():
        if name.lower().startswith("fontb") and name.lower().endswith(".txp"):
            page=int(name[5:-4])
            b=data[start:end]
            if len(b)!=1040+512*256: raise ValueError("Unexpected atlas geometry: "+name)
            atlas[page]=b[1040:]
    def pixels(gid):
        page,cell=divmod(gid,1296); row,col=divmod(cell,36)
        a=atlas.get(page)
        if a is None: raise ValueError("Missing atlas page "+str(page))
        out=[]
        for y in range(row*14,row*14+14):
            for x in range(col*14,col*14+14):
                bx=x//2
                p=((y//8)*16+bx//16)*128+(y%8)*16+bx%16
                out.append((a[p]>>(4*(x&1)))&15)
        return out
    rows=[]
    for c,code in chars.items():
        k=index(code)
        g=struct.unpack_from("<H",fnt,2*k)[0]
        metric=struct.unpack_from("<H",ftd,2*k)[0]
        row=dict(character=c,code=code.hex().upper(),glyph=g,metric=metric,metric_low=metric&255,
                 modeled_advance=15-(metric>>8) if metric>>8<15 else None)
        if not g:
            row["status"]="unmapped"
        else:
            row.update(bounds(pixels(g)))
            row["status"]="blank" if not row["occupied_pixels"] else "measured_texture"
            if row["ink_left"] is not None and row["modeled_advance"] is not None:
                row["raw_right_relative_to_advance"]=row["modeled_advance"]-(14-row["ink_right"])
        rows.append(row)
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start-decoded",type=pathlib.Path)
    p.add_argument("--expected-sha256",help="Independently verified hash of the exact diagnostic START")
    a=p.parse_args()
    report={"scope":"static atlas occupancy only; FTD low-byte drawing semantics and effective on-screen bearings not certified",
            "recipe_rows":recipe_rows(),"alias_rows":None}
    if a.start_decoded:
        data=a.start_decoded.read_bytes()
        digest=hashlib.sha256(data).hexdigest()
        if not a.expected_sha256 or digest!=a.expected_sha256.lower(): raise ValueError("START hash mismatch or missing expected hash")
        report.update(start_sha256=digest,alias_rows=audit_start(data))
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
