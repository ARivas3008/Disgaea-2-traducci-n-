#!/usr/bin/env python3
"""RC13D-P03: guarded dialogue buffer-reset diagnostic, not a release installer.
Only local exact RC13D-P02 ISO. Keeps all original delay slots and text banks.
"""
import argparse, hashlib, pathlib, struct, shutil, json
P=pathlib.Path
INPUT="fd156cd405fbf2faf26f1bc556c5640868e985a57d5ce73bc7dcf582a964989a"
OUTPUT="e7b04b495435ec3cae4344edb591533a80f74d6bbe0516b25c1342830628d115"
ELF_IN="effa889f894d6b098cae80d8b74f8e3a1ff597aac387fc028dbe860101c930d2"
ELF_OUT="44badc31e0b913bb7d48cdb485c15097b7230ce3f112909fa79e2762d28ed3d7"
ELF_OFF=859052032
ELF_SIZE=3713152
SITES=((0x0888f204,21,0xa6a03864),(0x08890f5c,18,0xa6403864),(0x08891234,18,0xa6403864),(0x08891320,18,0xa6403864),(0x088914b8,18,0xa6403864),(0x0889172c,18,0xa6403864),(0x0889176c,18,0xa6403864))
ROWS=(0x3874,0x38e4,0x3954)
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def jump(va):return 0x08000000|((va>>2)&0x3ffffff)
def pack(*w):return struct.pack("<"+"I"*len(w),*w)
def patch(elf):
    need(sha(elf)==ELF_IN,"ELF RC13D-P02 exact required")
    ph=struct.unpack_from("<I",elf,28)[0];seg=ph+64
    t,fo,va,pa,fs,ms,fl,al=struct.unpack_from("<8I",elf,seg)
    need((t,fo,va,pa,fs,ms,fl,al)==(1,0x18a4d0,0x08d41000,0,0x36c8,0x36c8,7,16),"segment pin")
    out=bytearray(elf);payload=bytearray()
    for addr,reg,word in SITES:
        off=addr-0x08804000+0x54
        need(elf[off:off+4]==pack(word),"reset preimage")
        target=va+fs+len(payload)
        # The original next instruction remains in the jump delay slot.
        payload.extend(pack(word,*[(40<<26)|(reg<<21)|o for o in ROWS],jump(addr+8),0))
        out[off:off+4]=pack(jump(target))
    start=fo+fs;end=start+len(payload)
    need(end<0x18f000 and not any(elf[start:end]),"empty resident extent")
    out[start:end]=payload
    struct.pack_into("<II",out,seg+16,fs+len(payload),fs+len(payload))
    need(out[0x18f000:]==elf[0x18f000:] and sha(out)==ELF_OUT,"bank and ELF pins")
    return bytes(out)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=P);p.add_argument("destination",type=P)
    p.add_argument("--diagnostic",action="store_true",required=True);a=p.parse_args()
    need(not a.destination.exists() and a.source.resolve()!=a.destination.resolve(),"new output required")
    need(file_sha(a.source)==INPUT,"ISO RC13D-P02 exact required")
    with a.source.open("rb") as f:f.seek(ELF_OFF);new=patch(f.read(ELF_SIZE))
    try:
        shutil.copyfile(a.source,a.destination)
        with a.destination.open("r+b") as f:f.seek(ELF_OFF);f.write(new)
        need(file_sha(a.destination)==OUTPUT,"diagnostic output hash")
    except BaseException:
        a.destination.unlink(missing_ok=True);raise
    print(json.dumps({"iso_sha256":OUTPUT,"elf_sha256":ELF_OUT,"reset_sites":len(SITES),"row_starts":[hex(o) for o in ROWS],"runtime_certified":False,"release_allowed":False},indent=2))
if __name__=="__main__":main()
