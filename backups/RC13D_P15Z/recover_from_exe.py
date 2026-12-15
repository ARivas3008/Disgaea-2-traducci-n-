#!/usr/bin/env python3
"""Recover P15Z embedded assets and reconstruct the base ISO locally.
Requires the user-provided original ISO and authentic P15Z Windows EXE.
No game content is distributed by this script. DLC runtime not covered.
"""
import argparse, gzip, hashlib, json, mmap, pathlib, re, struct, zlib

EXE_SHA = "3274c1566e66d9281c80a52c0dd3d8f68e9674d216457fe4cbf44f63a1d41411"
ISO_SHA = "afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
FINAL_SHA = "420edf5e21d20fd80088eb46d8250eda093738e9fa0e35ef99749262c2b8ff4f"

def sha(data): return hashlib.sha256(data).hexdigest()

def require(ok, msg):
    if not ok: raise ValueError(msg)

def extract(exe, dest):
    b = exe.read_bytes()
    require(sha(b) == EXE_SHA, "EXE P15Z incompatible")
    pe = struct.unpack_from("<I", b, 0x3c)[0]
    ns = struct.unpack_from("<H", b, pe+6)[0]
    sz = struct.unpack_from("<H", b, pe+20)[0]
    opt = pe+24
    image_base = struct.unpack_from("<Q", b, opt+24)[0]
    sections = []
    for i in range(ns):
        _, v, n, o = struct.unpack_from("<IIII", b, opt+sz+40*i+8)
        sections.append((v,n,o))
    def va(o):
        return next(image_base+v+o-r for v,n,r in sections if r<=o<r+n)
    def offset(a):
        return next(r+a-image_base-v for v,n,r in sections if image_base+v<=a<image_base+v+n)
    start = b.index(b'{\n  "version": "RC13D-P15Z experimental"')
    end = b.index(b'\n}\n',start)+3
    raw = b[start:end]
    m = json.loads(raw)
    require(m["p15z_sha256"] == FINAL_SHA, "manifiesto final incorrecto")
    dest.mkdir(parents=True,exist_ok=False)
    (dest/"overlay_manifest.json").write_bytes(raw)
    found = {}
    for q in re.finditer(b"\x1f\x8b\x08",b):
        o=q.start()
        try:
            z=zlib.decompressobj(31); data=z.decompress(b[o:],100_000_000)
        except zlib.error:
            continue
        if not z.eof: continue
        n=len(b)-o-len(z.unused_data)
        hits=list(re.finditer(re.escape(struct.pack("<QQ",va(o),n)),b))
        if len(hits)!=1: continue
        ptr,length=struct.unpack_from("<QQ",b,hits[0].start()-16)
        a=offset(ptr); name=b[a:a+length].decode("ascii")
        require(name.startswith("assets/"),"nombre embed inesperado")
        name=name.split("/",1)[1]
        require(re.fullmatch(r"[a-z0-9_]+\.(?:d2p|json)\.gz",name) and name not in found,"recurso inválido")
        payload=b[o:o+n]
        found[name]=sha(payload)
        (dest/name).write_bytes(payload)
    require(len(found)==72 and sum(x.endswith(".d2p.gz") for x in found)==70,"inventario incompleto")
    for rows in m.values():
        if isinstance(rows,list):
            for r in rows:
                require(found.get(r["delta"])==r["delta_sha256"],r["delta"])
    return m,found

def apply_delta(src,d):
    require(d[:6]==b"D2DP1\0","cabecera delta")
    i=6; out=bytearray()
    while i<len(d):
        op=d[i];i+=1
        if op==0:
            require(i==len(d),"datos tras fin")
            return out
        if op==1:
            a,n=struct.unpack_from("<QI",d,i);i+=12
            require(a+n<=len(src),"copia fuera de origen")
            out.extend(src[a:a+n])
        elif op==2:
            n=struct.unpack_from("<I",d,i)[0];i+=4
            require(i+n<=len(d),"literal truncado")
            out.extend(d[i:i+n]);i+=n
        else: raise ValueError("operación inválida")
    raise ValueError("delta sin terminador")

def reconstruct(original, dest, assets, m):
    require(original.resolve()!=dest.resolve(),"no sobrescribir ISO original")
    require(not dest.exists(),"destino existente")
    temp=dest.with_name(dest.name+".partial")
    require(not temp.exists(),"temporal existente")
    with original.open("rb") as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
        require(len(mm)==854360064 and sha(mm)==ISO_SHA,"ISO JP incompatible")
        base=apply_delta(mm,gzip.decompress((assets/"base.d2p.gz").read_bytes()))
    require(len(base)==862767104 and sha(base)==m["original"]["target_sha256"],"base incompatible")
    with temp.open("xb") as f: f.write(base)
    del base
    results=[]
    try:
        with temp.open("r+b") as f,mmap.mmap(f.fileno(),0) as mm:
            for stage,rows in m.items():
                if not isinstance(rows,list):continue
                for r in rows:
                    a=r["offset"]; src=mm[a:a+r["source_bytes"]]
                    require(sha(src)==r["source_sha256"],"origen "+r["name"])
                    raw=(assets/r["delta"]).read_bytes()
                    require(sha(raw)==r["delta_sha256"],"delta "+r["delta"])
                    dst=apply_delta(src,gzip.decompress(raw))
                    require(len(dst)==r["target_bytes"] and sha(dst)==r["target_sha256"],"destino "+r["name"])
                    mm[a:a+len(dst)]=dst
                    if r.get("size_offset"):
                        o=r["size_offset"]
                        require(struct.unpack_from("<I",mm,o)[0]==struct.unpack_from(">I",mm,o+4)[0]==r["source_size_value"],"tamaño ISO9660")
                        struct.pack_into("<I",mm,o,r["size_value"])
                        struct.pack_into(">I",mm,o+4,r["size_value"])
                h=sha(mm)
                require(h==m.get(stage+"_sha256",m["baseline_sha256"]),stage)
                results.append({"stage":stage,"deltas":len(rows),"sha256":h})
                print(stage,h,flush=True)
            require(sha(mm)==FINAL_SHA,"hash final")
            mm.flush()
        temp.rename(dest)
    except BaseException:
        temp.unlink(missing_ok=True)
        raise
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("exe",type=pathlib.Path);p.add_argument("original",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path);p.add_argument("assets",type=pathlib.Path)
    a=p.parse_args()
    m,found=extract(a.exe,a.assets)
    stages=reconstruct(a.original,a.output,a.assets,m)
    (a.assets/"recovery_report.json").write_text(json.dumps({"exe_sha256":EXE_SHA,"original_sha256":ISO_SHA,"final_sha256":FINAL_SHA,"assets":found,"stages":stages,"dlc_runtime":False,"windows_runtime":False},indent=2)+"\n")
if __name__=="__main__":main()
