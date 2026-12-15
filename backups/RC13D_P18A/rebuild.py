#!/usr/bin/env python3
"""P18A internal reproducer. P17B FULL ISO only; DLC assets unchanged."""
import argparse,hashlib,pathlib,shutil,struct
BASE="5f9f9907ceca671ee4d06b6a6cff3911e06b0a85d007750faef04c97276c421c"
TARGET="a6005ff1f441455400d2fbd3ed0b277f0323ebc6851d16d070b9e7aca2a6295a"
BEFORE="4dc652fd5fe7113950592e6eef3af9df77f7997418bc85edeb62cf7491af34fd"
AFTER="de7241ea0969596c20965fe16e16f6ce2e3b4e75be4d9979e1daec32b4ae8edd"
SIZE=862769152
ELF_OFF=859052032
SIZE_OFF=49314
HELPER=bytes.fromhex("2c00a88f9108093cb0552a3509000a11f0552a3507000a11e4562a3505000a1198572a3503000a1100000000e848240a000000007c85240a00000000")
PATCHES=[
(1335188,"54010424","19010424"),
(1335236,"79000724","b4000724"),
(1335348,"5c010424","21010424"),
(1335404,"5c010424","21010424"),
(1335460,"5c010424","21010424"),
(1335532,"5c010424","21010424"),
(1335596,"5c010424","21010424"),
(1335672,"5c010424","21010424"),
(1335736,"5c010424","21010424"),
(1335796,"5c010424","21010424"),
(1335852,"5c010424","21010424"),
(1335920,"5c010424","21010424"),
(1335988,"5c010424","21010424"),
(1336028,"54010424","19010424"),
(975460,"e848240e","4c19350e"),
# Additional list paths, mapped from VA 089156d8 / 0891578c.
(0x89156d8-0x8804000+84,"21502001","21500000"),
(0x891578c-0x8804000+84,"21502001","21500000"),
]
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def rebuild(src,dst):
    req(src.resolve()!=dst.resolve() and not dst.exists(),"new destination required")
    req(src.stat().st_size==SIZE and fsha(src)==BASE,"base mismatch")
    with src.open("rb") as f:
        f.seek(ELF_OFF);old=f.read(3715632)
        f.seek(SIZE_OFF);size=f.read(8)
    req(sha(old)==BEFORE and size==struct.pack("<I",len(old))+struct.pack(">I",len(old)),"EBOOT mismatch")
    phoff=struct.unpack_from("<I",old,28)[0]
    req(phoff==3715504 and struct.unpack_from("<H",old,44)[0]==4,"program header")
    ph=bytearray(old[phoff:phoff+128])
    seg,va,length=3713152,0x08d45c00,2348
    req(struct.unpack_from("<8I",ph,96)==(1,seg,va,0,length,length,5,16),"PT_LOAD mismatch")
    payload=old[seg:seg+length]+bytes(0x08d46530-va-length)+HELPER
    struct.pack_into("<II",ph,112,len(payload),len(payload))
    newph=(seg+len(payload)+15)&~15
    out=bytearray(old[:seg])+payload
    out.extend(bytes(newph-len(out)));out.extend(ph);struct.pack_into("<I",out,28,newph)
    for off,b,a in PATCHES:
        req(out[off:off+4]==bytes.fromhex(b),"callsite mismatch")
        out[off:off+4]=bytes.fromhex(a)
    req(len(out)==3715696 and sha(out)==AFTER,"target ELF mismatch")
    tmp=dst.with_name(dst.name+".partial")
    req(not tmp.exists(),"temporary exists")
    try:
        shutil.copyfile(src,tmp)
        with tmp.open("r+b") as f:
            f.seek(SIZE_OFF);f.write(struct.pack("<I",len(out))+struct.pack(">I",len(out)))
            f.seek(ELF_OFF);f.write(out)
        req(tmp.stat().st_size==SIZE and fsha(tmp)==TARGET,"target ISO mismatch")
        tmp.rename(dst)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    return TARGET
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=pathlib.Path);p.add_argument("destination",type=pathlib.Path)
    a=p.parse_args();print(rebuild(a.source,a.destination))
