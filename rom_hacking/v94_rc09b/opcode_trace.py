#!/usr/bin/env python3
"""RC09B: persistent MIPS opcode-fetch trace, not a translation or release."""
import argparse, hashlib, json, pathlib, shutil, struct
P=pathlib.Path
ISO="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
ELF="630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77"
SITE=0x08891574
BASE=0x08804000
CAVE=0x08d3f800
SLOTS=256
def sha(b): return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def ins(op,rt,rs,imm): return op<<26|rs<<21|rt<<16|(imm&65535)
def alu(fn,rd,rs,rt): return rs<<21|rt<<16|rd<<11|fn
def jump(addr): return 0x08000000|((addr>>2)&0x3ffffff)
def li(rt,v): return [ins(15,rt,0,v>>16),ins(13,rt,rt,v)]
def build_elf(b):
    need(sha(b)==ELF,"incorrect original decrypted ELF")
    off=SITE-BASE+0x54
    old=bytes.fromhex("b0d2658c0100033c")
    need(b[off:off+8]==old,"opcode fetch changed")
    ph=struct.unpack_from("<I",b,28)[0]
    need(ph==52 and struct.unpack_from("<H",b,44)[0]==1,"unexpected program headers")
    need(struct.unpack_from("<8I",b,ph)==(1,0x54,BASE,0x1612e0,0x188eb0,0x53b800,7,16),"original segment changed")
    # Re-execute the displaced load; preserve t0..t4 and all other state.
    # 16-byte entries: context, opcode cursor, opcode, selected record index.
    code=[0x8c65d2b0,ins(9,29,29,-32)]
    code += [ins(43,r,29,4*i) for i,r in enumerate(range(8,13))]
    addr_at=len(code);code += [0,0]
    code += [ins(35,9,8,0),ins(12,10,9,255),10<<16|10<<11|4<<6,
             alu(33,10,10,8),ins(9,10,10,16),ins(43,18,10,0),
             ins(43,5,10,4),ins(36,11,5,0),ins(43,11,10,8),
             ins(15,12,0,1),alu(33,12,12,18),ins(33,11,12,-0x33c6),
             ins(43,11,10,12),ins(9,9,9,1),ins(43,9,8,0)]
    code += [ins(35,r,29,4*i) for i,r in enumerate(range(8,13))]
    code += [ins(9,29,29,32),jump(SITE+8),0x3c030001]
    trace=(CAVE+4*len(code)+15)&~15
    code[addr_at:addr_at+2]=li(8,trace)
    payload=struct.pack("<%dI"%len(code),*code)
    payload+=bytes(trace-CAVE-len(payload))+struct.pack("<4I",0,0x52433942,16,SLOTS)+bytes(16*SLOTS)
    a=bytearray(b);fo=(len(a)+15)&~15;a.extend(bytes(fo-len(a)));a.extend(payload)
    newph=(len(a)+15)&~15;a.extend(bytes(newph-len(a)))
    a.extend(b[ph:ph+32]);a.extend(struct.pack("<8I",1,fo,CAVE,0,len(payload),len(payload),7,16))
    struct.pack_into("<I",a,28,newph);struct.pack_into("<H",a,44,2)
    a[off:off+8]=struct.pack("<II",jump(CAVE),0)
    return bytes(a),{"site":hex(SITE),"resume":hex(SITE+8),"trace":hex(trace),"slots":SLOTS,"resident_bytes":len(payload),"elf_sha256":sha(a)}
def build(iso,elf,out):
    need(fsha(iso)==ISO,"incorrect original ISO")
    need(not out.exists(),"output exists")
    a,q=build_elf(elf.read_bytes())
    need(65536+len(a)<1703936,"EBOOT extent overlap")
    try:
        shutil.copyfile(iso,out)
        with out.open("r+b") as f:
            f.seek(65536);f.write(a);f.seek(49304+10);f.write(struct.pack("<I",len(a))+struct.pack(">I",len(a)))
        q["iso_sha256"]=fsha(out)
    except BaseException:
        out.unlink(missing_ok=True);raise
    return q
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("iso","elf","output"):p.add_argument(n,type=P)
    p.add_argument("--diagnostic",action="store_true",required=True)
    x=p.parse_args();print(json.dumps(build(x.iso,x.elf,x.output),indent=2))
