#!/usr/bin/env python3
"""Read-only extraction of US name.txp and candidate donor glyphs.
Usage: python extract_names.py path/to/US.iso output_dir
A partial ISO is accepted only if the entire member matches the pinned SHA.
Requires Pillow and NumPy. Glyph bounds are half-open, local to a 128x16 slot.
"""
import hashlib, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

def sha(b): return hashlib.sha256(b).hexdigest()
def extract(iso, out, manifest):
    out.mkdir(parents=True,exist_ok=True)
    s=manifest["source"]
    with iso.open("rb") as f:
        f.seek(s["pack_offset"]); head=f.read(16)
        assert head[:8]==b"NISPACK\0"
        assert struct.unpack_from("<I",head,12)[0]==221
        f.seek(s["pack_offset"]+16+s["entry_index"]*44)
        entry=f.read(44)
        assert entry[:32].split(b"\0")[0]==b"name.txp"
        off,size,_=struct.unpack_from("<III",entry,32)
        assert s["pack_offset"]+off==s["offset"] and size==s["size"]
        f.seek(s["offset"]);raw=f.read(size)
    assert len(raw)==33808 and sha(raw)==s["txp_sha256"]
    assert struct.unpack_from("<8H",raw)==(256,256,16,0,16,16,1,1)
    pal=np.frombuffer(raw[16:80],np.uint8).reshape(16,4)
    packed=np.frombuffer(raw[1040:],np.uint8)
    b=packed.reshape(32,8,8,16).transpose(0,2,1,3).reshape(256,128)
    ii=np.empty((256,256),np.uint8);ii[:,::2]=b&15;ii[:,1::2]=b>>4
    rebuilt=(ii[:,::2]|(ii[:,1::2]<<4)).reshape(32,8,8,16).transpose(0,2,1,3).tobytes()
    assert raw[:1040]+rebuilt==raw
    def save(a,path):
        im=Image.fromarray(pal[a]);im.save(path)
        assert Image.open(path).convert("RGBA").tobytes()==im.tobytes()
        return im
    save(ii,out/"name_EN.png")
    indexed=Image.fromarray(ii,mode="P");indexed.putpalette(pal[:,:3].flatten().tolist());indexed.info["transparency"]=bytes(pal[:,3]);indexed.save(out/"name_EN_indices.png")
    assert Image.open(out/"name_EN_indices.png").convert("RGBA").tobytes()==pal[ii].tobytes()
    (out/"name_EN.txp").write_bytes(raw)
    (out/"palette_RGBA.json").write_text(json.dumps(pal.tolist(),indent=2)+"\n")
    def slot(k):
        x,y=(k//16)*128,(k%16)*16
        return ii[y:y+16,x:x+128]
    (out/"names").mkdir(exist_ok=True);(out/"glyphs").mkdir(exist_ok=True)
    labels=manifest["labels"]; assert len(labels)==22
    for k,label in enumerate(labels):
        safe="".join(c if c.isalnum() else "_" for c in label)
        save(slot(k),out/"names"/f"{k:02d}_{safe}.png")
    assert all(not slot(k).any() for k in range(22,32))
    assert np.array_equal(np.concatenate([slot(k) for k in range(16)],axis=0),ii[:,:128])
    glyphs=manifest["glyph_crops"]
    sheet=Image.new("RGB",(800,((len(glyphs)+7)//8)*112),(40,40,40));dr=ImageDraw.Draw(sheet)
    for j,(c,(k,l,r)) in enumerate(sorted(glyphs.items())):
        a=slot(k)[:,l:r];assert a.size and (a>=10).any()
        im=save(a,out/"glyphs"/f"U+{ord(c):04X}.png")
        x,y=(j%8)*100,(j//8)*112
        preview=im.resize((im.width*5,80),Image.Resampling.NEAREST)
        sheet.paste(preview,(x+5,y+20),preview);dr.text((x+5,y+3),f"{c} {k}:{l}-{r}",fill="white")
    sheet.save(out/"glyphs_preview.png")
    atlas=Image.fromarray(pal[ii]);bg=Image.new("RGB",atlas.size,(40,40,40));bg.paste(atlas,(0,0),atlas)
    bg.resize((768,768),Image.Resampling.NEAREST).save(out/"names_preview.png")
    print(f"{len(labels)} native labels, {len(glyphs)} donor crops, exact TXP round-trip")
if __name__=="__main__":
    manifest=json.loads(Path(__file__).with_name("manifest.json").read_text())
    extract(Path(sys.argv[1]),Path(sys.argv[2]),manifest)
