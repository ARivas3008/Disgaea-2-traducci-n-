#!/usr/bin/env python3
"""RC12P: reconstruct the corrected atlas and prepare guarded cumulative integration.

Usage:
  python integrate.py texture RC12O.txp RC12P.txp
  python integrate.py cumulative VERIFIED.iso ISO_SHA256 RC12O.txp chapter_overlay.json approved_prologue.json OUTPUT.iso

Requires revision.json and rc12o_manifest.json next to this script.
Cumulative mode needs a COMPLETE, recovered RC12F image with its earlier
narrative, FontB, 17 cards, FIN and approved prologue already applied.
"""
import hashlib, json, struct, shutil, sys, zlib, base64
from pathlib import Path
ROOT=Path(__file__).resolve().parent
R=json.loads((ROOT/"revision.json").read_text())
M=json.loads((ROOT/"rc12o_manifest.json").read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
def hash_file(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        while b:=f.read(4*1024*1024):h.update(b)
    return h.hexdigest()
def texture(b):
    require(len(b)==32848 and sha(b)==R["source_texture_sha256"],"RC12O texture mismatch")
    d=zlib.decompress(base64.b64decode(R["texture_xor_zlib_base64"],validate=True))
    require(len(d)==len(b),"Bad XOR length")
    out=bytes(x^y for x,y in zip(b,d))
    require(sha(out)==R["target_texture_sha256"],"RC12P texture mismatch")
    return out
def offset(b,va,size):
    require(b[:6]==b"\x7fELF\x01\x01","Decrypted ELF required")
    ph=struct.unpack_from("<I",b,28)[0];entry,n=struct.unpack_from("<HH",b,42)
    require(entry==32 and ph+n*entry<=len(b),"Invalid ELF headers")
    for i in range(n):
        t,fo,v,_,sz,_,_,_=struct.unpack_from("<8I",b,ph+i*entry)
        if t==1 and v<=va and va+size<=v+sz and fo+va-v+size<=len(b):return fo+va-v
    raise ValueError("VA outside mapped segment")
def renderer(b):
    for c in M["checks"]:
        p=offset(b,c["va"],c["size"])
        require(sha(b[p:p+c["size"]])==c["sha256"],"Renderer context conflict at "+hex(c["va"]))
    patch=bytes.fromhex(R["renderer_target_hex"])
    require(len(patch)==M["renderer_end"]-M["renderer_start"] and sha(patch)==R["target_renderer_sha256"],"Invalid patch")
    pos=offset(b,M["renderer_start"],len(patch))
    require(sha(b[pos:pos+len(patch)]) in (M["renderer_preimage_sha256"],R["source_renderer_sha256"],R["target_renderer_sha256"]),"Earlier executable modifications conflict")
    return b[:pos]+patch+b[pos+len(patch):]
def read_at(f,off,n):
    f.seek(off);b=f.read(n);require(len(b)==n,"Incomplete input")
    return b
def extent(f,path):
    pvd=read_at(f,16*2048,2048)
    require(pvd[:7]==b"\x01CD001\x01","Invalid ISO9660")
    root=pvd[156:190]
    lba,n=struct.unpack_from("<I",root,2)[0],struct.unpack_from("<I",root,10)[0]
    for part in path.split("/"):
        buf=read_at(f,lba*2048,n);found=[];i=0
        while i<len(buf):
            ln=buf[i]
            if not ln:i=(i//2048+1)*2048;continue
            r=buf[i:i+ln];i+=ln
            require(len(r)>=34,"Bad directory record")
            name=r[33:33+r[32]].split(b";")[0].decode("ascii",errors="replace")
            if name.upper()==part.upper():found.append((struct.unpack_from("<I",r,2)[0],struct.unpack_from("<I",r,10)[0]))
        require(len(found)==1,"Missing or duplicate ISO member: "+part)
        lba,n=found[0]
    return lba*2048,n
def name_extent(f):
    off,n=extent(f,"PSP_GAME/USRDIR/TXPPACK.DAT")
    head=read_at(f,off,16)
    require(head[:8]==b"NISPACK\0","Unexpected TXPPACK")
    count=struct.unpack_from("<I",head,12)[0]
    require(0<count<=4096 and 16+44*count<=n,"Invalid NISPACK inventory")
    entries=read_at(f,off+16,count*44);found=[]
    for i in range(count):
        r=entries[44*i:44*(i+1)]
        if r[:32].split(b"\0")[0]==b"name.txp":
            rel,size=struct.unpack_from("<II",r,32)
            require(size==32848 and rel+size<=n,"Invalid name.txp extent")
            found.append((off+rel,size))
    require(len(found)==1,"Missing or duplicate name.txp")
    return found[0]
def graphic_checks(chapter,approved):
    c=chapter.read_bytes();a=approved.read_bytes()
    require(sha(c)=="d6c3bc625e64bcd3c2cdd220c68db4de9e0b32c53dece5e8357fea3aa3cd699b","Chapter manifest mismatch")
    require(sha(a)=="5840a3beccc25b54fad56654e9392089eba817bc5d48c23afc7aecf8dad8b3a8","Approved prologue manifest mismatch")
    records=json.loads(c)["records"];pr=json.loads(a)["records"][0]
    require(len(records)==20 and sum(r["name"]=="name.txp" for r in records)==1 and sum(r["name"]==pr["name"] for r in records)==1,"Invalid graphic inventory")
    return [pr if r["name"]==pr["name"] else r for r in records if r["name"]!="name.txp"]
def integrate(src,expected,base_txp,chapter,approved,dst):
    require(src.resolve()!=dst.resolve() and not dst.exists(),"Output already exists")
    require(hash_file(src)==expected,"Recovered cumulative ISO hash mismatch")
    checks=graphic_checks(chapter,approved);tx=texture(base_txp.read_bytes())
    with src.open("rb") as f:
        total=src.stat().st_size
        pvd=read_at(f,16*2048,2048)
        require(total>=854360064 and total%2048==0 and struct.unpack_from("<I",pvd,80)[0]*2048<=total,"Incomplete ISO")
        for path in ("PSP_GAME/USRDIR/SOUND_01_JP.DAT","PSP_GAME/USRDIR/SOUND_02_JP.DAT"):
            o,n=extent(f,path);require(n>0 and o+n<=total,"Incomplete audio member")
        no,ns=name_extent(f);eo,es=extent(f,"PSP_GAME/SYSDIR/EBOOT.BIN")
        require(no+ns<=total and eo+es<=total,"Incomplete member")
        require(sha(read_at(f,no,ns)) in ("08ee9d44d424c4bf9f318bf49d54712ea562035431656734ed5d6afe8e1eecf5",R["source_texture_sha256"],R["target_texture_sha256"]),"Unexpected cumulative name.txp")
        elf=read_at(f,eo,es);newelf=renderer(elf)
        for r in checks:require(sha(read_at(f,r["offset"],r["size"]))==r["sha256_modified"],"Missing approved graphic: "+r["name"])
    tmp=dst.with_name(dst.name+".tmp");require(not tmp.exists(),"Temporary file exists")
    try:
        shutil.copyfile(src,tmp)
        with tmp.open("r+b") as f:
            f.seek(no);f.write(tx);f.seek(eo);f.write(newelf);f.flush()
            require(read_at(f,no,ns)==tx and read_at(f,eo,es)==newelf,"Readback mismatch")
            for r in checks:require(sha(read_at(f,r["offset"],r["size"]))==r["sha256_modified"],"Graphic changed: "+r["name"])
        tmp.rename(dst)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    print(hash_file(dst))
if __name__=="__main__":
    cmd,*args=sys.argv[1:]
    if cmd=="texture":
        src,dst=map(Path,args);require(not dst.exists(),"Output exists");dst.write_bytes(texture(src.read_bytes()))
    elif cmd=="cumulative":
        src,expected,tex,chap,pro,dst=args
        integrate(Path(src),expected,Path(tex),Path(chap),Path(pro),Path(dst))
    else:raise ValueError("Unknown command")
