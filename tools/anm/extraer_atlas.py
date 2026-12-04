#!/usr/bin/env python3
"""Static ANM atlas extraction. Requires numpy and Pillow; never edits source."""
import argparse, csv, hashlib, json, struct, sys
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from auditar_iso import read, record, walk, lzs, u32

def sha(b):
    return hashlib.sha256(b).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def blocks(y):
    p = 16
    for k in range(u32(y)):
        n = u32(y, p)
        require(n >= 64 and p+n <= len(y), "block extent")
        yield k, p+4, y[p+4:p+n]
        p += n
    require(p == len(y), "container tail")

def extract(b):
    h = struct.unpack_from("<10H", b)
    o = struct.unpack_from("<10I", b, 20)
    require(o[0] == 60 and list(o[:9]) == sorted(o[:9]) and o[8] <= len(b), "section offsets")
    require(o[4]-o[3] == h[4]*8 and o[5]-o[4] == h[5]*12, "descriptor counts")
    pos = o[8]-4
    palettes = []
    for i in range(h[4]):
        n, end = struct.unpack_from("<II", b, o[3]+i*8)
        start = end-4-n*4
        require(n > 0 and n%16 == 0 and start >= pos and end-4 <= len(b), "CLUT extent")
        palettes.append((start, b[start:end-4]))
        pos = end-4
    planes = []
    for i in range(h[5]):
        w, hh, bits, a, c, flag, end = struct.unpack_from("<HHBBBBI", b, o[4]+i*12)
        require(w > 0 and hh > 0 and bits in (4,8) and flag in (0,1) and (a,c)==(16,16), "texture descriptor")
        size = w*hh*bits//8
        require(pos+size == (end-4 if end else len(b)), "plane extent")
        planes.append((pos,w,hh,bits,flag,b[pos:pos+size]))
        pos += size
    require(pos == len(b), "block tail")
    return palettes, planes

def indices(raw,w,h,bits,sw):
    stride = w*bits//8
    a = np.frombuffer(raw,np.uint8)
    if sw:
        require(h%8==0 and stride%16==0, "swizzle alignment")
        a = a.reshape(h//8,stride//16,8,16).transpose(0,2,1,3).reshape(h,stride)
    else:
        a = a.reshape(h,stride)
    if bits == 4:
        v = np.empty((h,w),np.uint8)
        v[:,::2], v[:,1::2] = a&15, a>>4
    else:
        v = a
    return v

def repack(v,bits,sw):
    h,w = v.shape
    a = v[:,::2] | (v[:,1::2]<<4) if bits == 4 else v
    if sw:
        a = a.reshape(h//8,8,a.shape[1]//16,16).transpose(0,2,1,3)
    return a.tobytes()

def resources(f):
    pvd=read(f,16*2048,2048)
    entries={p.rsplit("/",1)[-1]:(l*2048,s) for p,l,s,fl in walk(f,*record(pvd[156:])[:2]) if not fl&2}
    for pack in ("ANMPACK.DAT","SHORTANIMEPACK.DAT","CUTINPACK.DAT"):
        off,size=entries[pack]
        head=read(f,off,16)
        require(head[:8]==b"NISPACK\0","NISPACK magic")
        count=u32(head,12)
        table=read(f,off+16,count*44)
        for j in range(count):
            t=table[j*44:(j+1)*44]
            name=t[:32].split(b"\0")[0].decode("ascii")
            a,n,_=struct.unpack_from("<III",t,32)
            require(a>=16+count*44 and a+n<=size,"NISPACK extent")
            x=read(f,off+a,n)
            yield pack,j,name,lzs(x) if name.endswith(".lzs") else x
    y=lzs(read(f,*entries["START_JP.LZS"]))
    count=u32(y)
    base=16+32*count
    prev=0
    for j in range(count):
        end=u32(y,16+32*j)
        name=y[20+32*j:48+32*j].split(b"\0")[0].decode("ascii")
        require(prev<=end<=len(y)-base,"START extent")
        if name=="anm0000.dat":
            yield "START_JP.LZS",j,name,y[base+prev:base+end]
        prev=end
    require(base+prev==len(y),"START tail")

def run(iso,out,png=False):
    out.mkdir(parents=True,exist_ok=True)
    if png: (out/"previews").mkdir(exist_ok=True)
    unique=set(); palettes=set(); combinations=set(); counts={}
    with iso.open("rb") as f, (out/"ATLAS.tsv").open("w",encoding="utf-8",newline="") as g:
        w=csv.writer(g,delimiter="\t",lineterminator="\n")
        w.writerow("pack index member block plane offset width height bits swizzle sha_raw sha_indices sha_clut_tables".split())
        for pack,j,name,y in resources(f):
            c=counts.setdefault(pack,Counter())
            c["resources"]+=1
            for k,p,b in blocks(y):
                ps,ts=extract(b)
                c["blocks"]+=1
                c["clut_tables"]+=len(ps)
                palettes.update(sha(pa) for _,pa in ps)
                for ti,(off,ww,hh,bits,flag,raw) in enumerate(ts):
                    v=indices(raw,ww,hh,bits,flag)
                    require(repack(v,bits,flag)==raw,"index round-trip")
                    key=(ww,hh,bits,sha(v.tobytes()))
                    unique.add(key)
                    c["planes"]+=1
                    w.writerow((pack,j,name,k,ti,p+off,ww,hh,bits,flag,sha(raw),key[-1],";".join(sha(pa) for _,pa in ps)))
                    sz=4*(1<<bits)
                    banks={sha(pa[q:q+sz]):pa[q:q+sz] for _,pa in ps for q in range(0,len(pa)-sz+1,sz)}
                    c["candidate_pairs"]+=len(banks)
                    for ph,pa in banks.items():
                        pair=key+(ph,)
                        if pair in combinations: continue
                        combinations.add(pair)
                        if png:
                            rgba=np.frombuffer(pa,np.uint8).reshape(-1,4)[v]
                            Image.fromarray(rgba).save(out/"previews"/(key[-1]+"_"+ph+f"_{ww}x{hh}_{bits}.png"))
    result={"packs":counts,"unique_index_planes":len(unique),"unique_clut_tables":len(palettes),"unique_candidate_pairs":len(combinations),"frame_palette_links_certified":False,"beta_testing":False}
    (out/"QA.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("iso",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--png",action="store_true",help="local candidate previews, not certified frame palettes")
    a=p.parse_args()
    run(a.iso,a.out,a.png)
