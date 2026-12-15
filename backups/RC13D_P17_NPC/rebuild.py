#!/usr/bin/env python3
"""Internal P17 NPC reconstruction from exact P16A; not a distributable patcher."""
import argparse,hashlib,pathlib,shutil,struct,subprocess,tempfile

BASE="01bb78cbcd8ffdab5a0832f507f2056c5d0b0c53e14ac24ef4f70a2be87d3642"
TARGET="dc41df8340b716922cbdd71abe4532fe17c4e98c9bce6fdd53b6b6429a4f4c0d"
OLD_ELF="5811a6aff19411a2152a3fec9e58ce18da0876e55dc2b4649c2ce25eac5f6f35"
NEW_ELF="08dacd31083cfffc12f51c848a4f4ca274254407c78490be756792031c0823f6"
SOURCE="27adaa27a12851754981eeb720646c22a0f50eef7deed7eaf666fea5480a7315"
HELPER="52b17818d885923a6f57823abff696a4002efc0da8117d05195ae51aa55ecb23"
SIZE=862767104
NEW_SIZE=862769152
ELF_OFF=859052032
SIZE_FIELD=49314
SEG=0x38a880
NPC_VA=0x08d46300
PATCHES=((1186680,"38a1220e","c018350e"),(1245788,"38a1220e","c218350e"))

def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def compile_helper(source,tmp):
    require(fsha(source)==SOURCE,"source SHA mismatch")
    obj=tmp/"npc_layout.o";elf=tmp/"npc_layout.elf";bin=tmp/"npc_layout.bin"
    subprocess.run(["clang","--target=mipsel-none-elf","-march=mips2","-modd-spreg","-mno-abicalls","-fno-pic","-c",str(source),"-o",str(obj)],check=True)
    subprocess.run(["ld.lld","-m","elf32ltsmip","-Ttext=0x8d46300","-e","npc_title_a",str(obj),"-o",str(elf)],check=True)
    subprocess.run(["llvm-objcopy","-O","binary","--only-section=.text",str(elf),str(bin)],check=True)
    b=bin.read_bytes()
    require(len(b)==556 and sha(b)==HELPER,"helper SHA mismatch")
    return b

def rebuild(src,dst,helper):
    require(src.resolve()!=dst.resolve() and not dst.exists(),"new destination required")
    require(src.stat().st_size==SIZE and fsha(src)==BASE,"P16A ISO mismatch")
    require(len(helper)==556 and sha(helper)==HELPER,"helper mismatch")
    with src.open("rb") as f:
        f.seek(ELF_OFF);old=f.read(3715056)
        f.seek(SIZE_FIELD);size=f.read(8)
        f.seek(16*2048);pvd=f.read(2048)
    require(sha(old)==OLD_ELF and size==struct.pack("<I",len(old))+struct.pack(">I",len(old)),"EBOOT mismatch")
    require(pvd[:7]==b"\x01CD001\x01" and pvd[80:88]==struct.pack("<I",SIZE//2048)+struct.pack(">I",SIZE//2048),"volume mismatch")
    phoff=struct.unpack_from("<I",old,28)[0]
    require(phoff==3714928 and struct.unpack_from("<H",old,44)[0]==4,"program headers mismatch")
    ph=bytearray(old[phoff:phoff+128])
    require(struct.unpack_from("<IIIIIIII",ph,96)==(1,SEG,0x08d45c00,0,1772,1772,5,16),"segment mismatch")
    payload=old[SEG:SEG+1772]+bytes(NPC_VA-(0x08d45c00+1772))+helper
    struct.pack_into("<II",ph,112,len(payload),len(payload))
    newph=(SEG+len(payload)+15)&~15
    target=bytearray(old[:SEG]);target.extend(payload);target.extend(bytes(newph-len(target)));target.extend(ph)
    struct.pack_into("<I",target,28,newph)
    for offset,before,after in PATCHES:
        require(target[offset:offset+4]==bytes.fromhex(before),"callsite mismatch")
        target[offset:offset+4]=bytes.fromhex(after)
    require(len(target)==3715632 and sha(target)==NEW_ELF,"target EBOOT mismatch")
    require((ELF_OFF+len(target)+2047)//2048*2048==NEW_SIZE,"new volume size mismatch")
    temp=dst.with_name(dst.name+".partial")
    require(not temp.exists(),"temporary file exists")
    try:
        shutil.copyfile(src,temp)
        with temp.open("r+b") as f:
            f.seek(SIZE_FIELD);f.write(struct.pack("<I",len(target))+struct.pack(">I",len(target)))
            f.seek(ELF_OFF);f.write(target);f.truncate(NEW_SIZE)
            f.seek(16*2048+80);f.write(struct.pack("<I",NEW_SIZE//2048)+struct.pack(">I",NEW_SIZE//2048))
        require(temp.stat().st_size==NEW_SIZE and fsha(temp)==TARGET,"target ISO SHA mismatch")
        temp.rename(dst)
    except BaseException:
        temp.unlink(missing_ok=True);raise
    return TARGET

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=pathlib.Path);ap.add_argument("destination",type=pathlib.Path)
    a=ap.parse_args()
    with tempfile.TemporaryDirectory() as td:
        b=compile_helper(pathlib.Path(__file__).with_name("npc_layout.s"),pathlib.Path(td))
        print(rebuild(a.source,a.destination,b))
