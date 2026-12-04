#!/usr/bin/env python3
"""Read-only ISO9660/NISPACK/LZS/map/TXP audit for ULJS00183.
Usage: python audit.py game.iso output_dir
No game assets are exported. Requires Python 3.9+.
"""
import csv, hashlib, struct, sys
from pathlib import Path
from collections import Counter
def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b,p=0): return struct.unpack_from("<I",b,p)[0]
def read(f,o,n):
    f.seek(o); b=f.read(n)
    if len(b)!=n: raise ValueError("truncated read")
    return b
def record(b):
    return u32(b,2),u32(b,10),b[25],b[33:33+b[32]]
def walk(f,lba,size,prefix=""):
    data=read(f,lba*2048,size); pos=0
    while pos<len(data):
        n=data[pos]
        if not n:
            pos=(pos//2048+1)*2048; continue
        l,s,flags,name=record(data[pos:pos+n]); pos+=n
        if name in (b"\x00",b"\x01"): continue
        name=name.decode("ascii").split(";")[0]; path=prefix+"/"+name
        yield path,l,s,flags
        if flags&2: yield from walk(f,l,s,path)
def lzs(x):
    outsize,insize,key=struct.unpack_from("<III",x,4)
    if len(x)!=4+insize or key>255: raise ValueError("LZS header")
    y=bytearray(); i=16
    while i<len(x):
        a=x[i]; i+=1
        if a!=key: y.append(a); continue
        d=x[i]; i+=1
        if d==key: y.append(d); continue
        if d>key: d-=1
        n=x[i]; i+=1
        if not 0<d<=len(y): raise ValueError("LZS offset")
        chunk=y[-d:]
        y.extend((chunk*((n+d-1)//d))[:n])
        if len(y)>outsize: raise ValueError("LZS overflow")
    if len(y)!=outsize: raise ValueError("LZS output size")
    return bytes(y)
def txp(x):
    w,h,mode,aux,n,a,b,c=struct.unpack_from("<8H",x)
    assert w and h and mode in (16,256) and 0<n<=mode
    palette=x[16:16+4*n]; packed=x[16+4*n:]
    bits=4 if mode==16 else 8
    idx=bytes(v for b in packed for v in (b&15,b>>4)) if bits==4 else packed
    assert len(idx)==w*h and max(idx)<n
    reconstructed=bytes(idx[i]|(idx[i+1]<<4) for i in range(0,len(idx),2)) if bits==4 else idx
    assert x==x[:16]+palette+reconstructed
    colors=[palette[i:i+4] for i in range(0,len(palette),4)]
    rgba=b"".join(colors[i] for i in idx)
    return w,h,bits,n,sha(rgba)
def write(out,name,header,rows):
    with (out/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n"); w.writerow(header); w.writerows(rows)
def main(iso,out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]; maps=[]; components=[]; textures=[]; files=[]; sound=[]
    with iso.open("rb") as f:
        pvd=read(f,16*2048,2048)
        assert pvd[:7]==b"\x01CD001\x01" and u32(pvd,80)*2048==iso.stat().st_size
        entries=list(walk(f,*record(pvd[156:])[:2]))
        for path,l,s,flags in entries:
            assert l*2048+s<=iso.stat().st_size
            if flags&2: continue
            offset=l*2048
            f.seek(offset); h=hashlib.sha256(); left=s
            while left:
                b=f.read(min(left,4*1024*1024)); assert b; h.update(b); left-=len(b)
            files.append([path,l,offset,s,h.hexdigest()])
            name=path.rsplit("/",1)[-1]
            head=read(f,offset,min(s,16))
            if name in ("SOUND_01_JP.DAT","SOUND_02_JP.DAT"):
                count=u32(head); data=read(f,offset+4,count*8)
                for j in range(count):
                    a,n=struct.unpack_from("<II",data,j*8)
                    assert a+n<=s
                    sound.append([name,j,a,n,"OK"])
            if head[:8]!=b"NISPACK\0": continue
            count=u32(head,12); table=read(f,offset+16,count*44)
            for j in range(count):
                t=table[j*44:(j+1)*44]
                nm=t[:32].split(b"\0")[0].decode("ascii")
                o,n,aux=struct.unpack_from("<III",t,32)
                assert 16+count*44<=o and o+n<=s
                x=read(f,offset+o,n); compressed=nm.endswith(".lzs")
                y=lzs(x) if compressed else x
                rows.append([name,j,nm,offset+o,n,aux,sha(x),"LZS_OK" if compressed else "RAW",len(y),sha(y)])
                if nm.lower().endswith(".txp"):
                    textures.append([name,j,nm,*txp(x),"OK"])
                if name=="MAPPACK.DAT":
                    if not compressed:
                        maps.append([nm,"DATPSP_DIRECTO",0,"sin MDA empaquetado"]); continue
                    c=u32(y); base=16+32*c; prev=0; names=[]
                    assert 0<c<100 and base<=len(y)
                    for k in range(c):
                        end=u32(y,16+32*k)
                        member=y[20+32*k:48+32*k].split(b"\0")[0].decode("ascii")
                        assert prev<=end<=len(y)-base and "." in member
                        d=y[base+prev:base+end]; names.append(member)
                        components.append([nm,k,member,base+prev,len(d),d[:4].hex(),sha(d)])
                        prev=end
                    assert base+prev==len(y)
                    maps.append([nm,"TABLA_OK",c,",".join(names)])
    write(out,"ISO_FILES.tsv",["ruta","lba","offset_iso","bytes","sha256"],files)
    write(out,"NISPACK.tsv",["contenedor","indice","recurso","offset_iso","bytes","campo_aux","sha256","estado","bytes_decodificados","sha256_decodificado"],rows)
    write(out,"MAPAS.tsv",["mapa","estado_binario","componentes","detalle"],maps)
    write(out,"MAPAS_COMPONENTES.tsv",["mapa","indice","nombre","offset_decodificado","bytes","magic","sha256"],components)
    write(out,"TXP_QA.tsv",["contenedor","indice","nombre","ancho","alto","bits","paleta","sha256_rgba","estado"],textures)
    write(out,"SONIDO_EXTENTS.tsv",["contenedor","indice","offset","bytes","estado"],sound)
    print(len(files),len(rows),Counter(r[7] for r in rows),len(maps),len(components),len(textures),len(sound))
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
