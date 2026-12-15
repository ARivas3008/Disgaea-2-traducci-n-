#!/usr/bin/env python3
"""Development-only reconstruction of P16A from the exact P16 ISO.
Needs clang/lld/llvm-objcopy with MIPS support. No game assets included.
"""
import argparse, hashlib, pathlib, shutil, struct, subprocess, tempfile

BASE="7b11f5fa4003f58b8e5234f290e05df528b24388a1340aeaee81f8d2320cf020"
TARGET="01bb78cbcd8ffdab5a0832f507f2056c5d0b0c53e14ac24ef4f70a2be87d3642"
OLD_ELF="148afe2aba98833ffb47f0f0dec6530192813fa591754dbd900dec8008c2e75a"
NEW_ELF="5811a6aff19411a2152a3fec9e58ce18da0876e55dc2b4649c2ce25eac5f6f35"
HELPER="abccd1967f5debef2ca1d83485431929d2d90227b8dd6cecdf177f2414ecb0c9"
SOURCE="ec26e23a7f2dea658d3726fd78168bd6aefcd4a3a4b25140191f7e178040b3d2"
ISO_SIZE=862767104
ELF_OFFSET=859052032
SIZE_FIELD=49314
SEG=0x38a880

def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def check(ok,msg):
    if not ok:raise ValueError(msg)
def compile_helper(source,tmp):
    check(fsha(source)==SOURCE,"source mismatch")
    obj=tmp/"layout.o";elf=tmp/"layout.elf";bin=tmp/"layout.bin"
    subprocess.run(["clang","--target=mipsel-none-elf","-march=mips2","-modd-spreg","-mno-abicalls","-fno-pic","-c",str(source),"-o",str(obj)],check=True)
    subprocess.run(["ld.lld","-m","elf32ltsmip","-Ttext=0x08d45c00","-e","layout",str(obj),"-o",str(elf)],check=True)
    subprocess.run(["llvm-objcopy","-O","binary","--only-section=.text",str(elf),str(bin)],check=True)
    b=bin.read_bytes()
    check(len(b)==1772 and sha(b)==HELPER,"compiled helper mismatch")
    return b

def rebuild(src,dst,helper):
    check(src.resolve()!=dst.resolve() and not dst.exists(),"new destination required")
    check(src.stat().st_size==ISO_SIZE and fsha(src)==BASE,"P16 ISO mismatch")
    check(sha(helper)==HELPER and len(helper)==1772,"helper mismatch")
    with src.open("rb") as f:
        f.seek(ELF_OFFSET);old=f.read(3714832)
        f.seek(SIZE_FIELD);size=f.read(8)
    check(sha(old)==OLD_ELF and size==struct.pack("<I",len(old))+struct.pack(">I",len(old)),"original EBOOT mismatch")
    phoff=struct.unpack_from("<I",old,28)[0]
    check(phoff==3714704 and struct.unpack_from("<H",old,44)[0]==4,"program header mismatch")
    ph=bytearray(old[phoff:phoff+128])
    check(struct.unpack_from("<IIIIIIII",ph,96)==(1,SEG,0x08d45c00,0,1545,1545,5,16),"segment mismatch")
    struct.pack_into("<II",ph,112,len(helper),len(helper))
    newph=(SEG+len(helper)+15)&~15
    target=bytearray(old[:SEG]);target.extend(helper)
    target.extend(bytes(newph-len(target)));target.extend(ph)
    struct.pack_into("<I",target,28,newph)
    check(len(target)==3715056 and ELF_OFFSET+len(target)<=ISO_SIZE and sha(target)==NEW_ELF,"target EBOOT mismatch")
    temp=dst.with_name(dst.name+".partial")
    check(not temp.exists(),"temporary exists")
    try:
        shutil.copyfile(src,temp)
        with temp.open("r+b") as f:
            f.seek(SIZE_FIELD);f.write(struct.pack("<I",len(target))+struct.pack(">I",len(target)))
            f.seek(ELF_OFFSET);f.write(target)
        check(temp.stat().st_size==ISO_SIZE and fsha(temp)==TARGET,"target ISO mismatch")
        temp.rename(dst)
    except BaseException:
        temp.unlink(missing_ok=True);raise
    return TARGET

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=pathlib.Path);ap.add_argument("destination",type=pathlib.Path)
    a=ap.parse_args()
    with tempfile.TemporaryDirectory() as td:
        helper=compile_helper(pathlib.Path(__file__).with_name("layout.s"),pathlib.Path(td))
        print(rebuild(a.source,a.destination,helper))
