#!/usr/bin/env python3
"""RC10B disk-backed cursor diagnostic; original text split, not Spanish integration.
Read a bounded bank entry from the EBOOT tail, validate and resume the native cursor.
No commercial data shipped; fixture derived from the user's original ISO.
"""
import argparse,hashlib,json,pathlib,struct,shutil
P=pathlib.Path
ISO="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
ELF="630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77"
RECORD="9e4557f3ce1a57b0d696047b7eaddf44b06c479016471430830fe2bc0e5653b7"
BASE=0x08804000; SITE=0x08891574; CAVE=0x08d3f800
BANK=0x1c0000
PATH=b"disc0:/PSP_GAME/SYSDIR/EBOOT.BIN\0"
def fnv(b):
    h=2166136261
    for c in b:h=((h^c)*16777619)&0xffffffff
    return h
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def ins(op,rt,rs,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def alu(fn,rd,rs,rt):return rs<<21|rt<<16|rd<<11|fn
def jump(addr):return 0x08000000|((addr>>2)&0x3ffffff)
def record(iso):
    with iso.open("rb") as f:
        f.seek(508264448);p=f.read(3362798)
    need(sha(p)=="9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812","SCRIPTPACK")
    h=1468;need(p[h:h+32].split(b"\0")[0]==b"talk01_jp.dat","member")
    o,z=struct.unpack_from("<II",p,h+32);t=p[o:o+z]
    n,m=struct.unpack_from("<II",t);b=8+32*n
    a=b+struct.unpack_from("<I",t,8+32*920)[0];z=b+struct.unpack_from("<I",t,8+32*921)[0]
    need(a==0x29ceb and sha(t[a:z])==RECORD,"record identity")
    return t[a:z]
def build_elf(b,body):
    need(sha(b)==ELF and sha(body)==RECORD,"original pins")
    off=SITE-BASE+0x54
    need(b[off:off+8]==bytes.fromhex("b0d2658c0100033c"),"site")
    ph=struct.unpack_from("<I",b,28)[0]
    need(ph==52 and struct.unpack_from("<H",b,44)[0]==1,"headers")
    need(struct.unpack_from("<8I",b,ph)==(1,0x54,BASE,0x1612e0,0x188eb0,0x53b800,7,16),"segment")
    # Same original text, different two-row stream, no terminal included.
    # The original terminal is fetched only after restoring the cursor.
    start,end=85,117
    old=body[start:end];need(old[0]==1 and old[-1]==0 and body[end]==2,"span")
    txt=old[1:-1].decode("cp932");parts=[txt[:6],txt[6:]]
    overlay=b"".join(b"\x01"+s.encode("cp932")+b"\0" for s in parts)
    need("".join(parts)==txt and all(len(s)<=27 for s in parts),"test split")
    code=[];labels={};fix=[];rel=[]
    def emit(w):code.append(w)
    def label(s):labels[s]=CAVE+4*len(code)
    def li(r,v):
        if isinstance(v,str):rel.append((len(code),r,v));v=0
        emit(ins(15,r,0,v>>16));emit(ins(13,r,r,v))
    def br(op,rs,rt,s):fix.append((len(code),op,rs,rt,s));emit(0);emit(0)
    def go(s):br(4,0,0,s)
    def mov(d,s):emit(alu(33,d,s,0))
    def add(d,s,v):emit(ins(9,d,s,v))
    def lw(d,s,o):emit(ins(35,d,s,o))
    def sw(d,s,o):emit(ins(43,d,s,o))
    def lbu(d,s,o=0):emit(ins(36,d,s,o))
    # registers: t0=state, t1..t7 scratch; a1 is cursor output.
    emit(0x8c65d2b0);add(29,29,-96)
    regs=list(range(8,16))+[1,2,3,4,6,7,24,25,31]
    for i,r in enumerate(regs):sw(r,29,4*i)
    sw(5,29,68) # original cursor, deliberate a1 output
    emit(alu(16,9,0,0));sw(9,29,72) # HI
    emit(alu(18,9,0,0));sw(9,29,76) # LO
    li(8,"state");lw(9,8,0)
    br(4,9,0,"lookup")
    br(5,9,18,"exit") # other contexts use their own native cursor
    li(10,"overlay_end")
    br(5,5,10,"active_other")
    lw(5,8,4);sw(0,8,0);sw(5,8,16)
    lw(9,8,12);add(9,9,1);sw(9,8,12);go("exit")
    label("active_other")
    # If the native cursor has left the overlay, never restore stale state.
    li(11,"overlay");emit(alu(43,12,5,11));br(5,12,0,"cancel")
    emit(alu(43,12,5,10));br(5,12,0,"exit")
    label("cancel");sw(0,8,0);lw(9,8,20);add(9,9,1);sw(9,8,20);go("exit")
    label("lookup")
    # Range check before looking behind/ahead. Full record comparison establishes identity.
    li(9,0x08800000+start);emit(alu(43,10,5,9));br(5,10,0,"exit")
    li(9,0x0a000000-len(body)+start+1);emit(alu(43,10,5,9));br(4,10,0,"exit")
    lbu(9,5);add(10,0,1);br(5,9,10,"exit")
    add(9,5,-start);li(10,"record");add(11,0,len(body))
    label("compare");lbu(12,9);lbu(13,10);br(5,12,13,"exit")
    add(9,9,1);add(10,10,1);add(11,11,-1);br(5,11,0,"compare")
    # Bounded file I/O, same PSP import stubs and seek ABI as RC08.
    # Commit owner/resume only after successful read and integrity check.
    def call(addr):emit(0x0c000000|((addr>>2)&0x3ffffff));emit(0)
    li(4,"path");add(5,0,1);mov(6,0);call(0x08964af0);br(1,2,0,"io_fail")
    sw(2,29,80);mov(4,2);li(6,BANK);mov(7,0);mov(5,0);mov(8,0)
    call(0x08964af8);li(9,BANK);br(5,2,9,"close_fail");br(5,3,0,"close_fail")
    lw(4,29,80);li(5,"overlay");add(6,0,len(overlay));call(0x08964aa8);sw(2,29,84)
    lw(4,29,80);call(0x08964ac0);br(5,2,0,"io_fail")
    lw(9,29,84);add(10,0,len(overlay));br(5,9,10,"io_fail")
    li(9,"overlay");add(10,0,len(overlay));li(11,2166136261);li(12,16777619)
    label("checksum");lbu(13,9);emit(alu(38,11,11,13))
    emit(alu(25,0,11,12));emit(alu(18,11,0,0))
    add(9,9,1);add(10,10,-1);br(5,10,0,"checksum")
    li(12,fnv(overlay));br(5,11,12,"io_fail")
    lw(5,29,68);li(8,"state")
    lw(9,8,36);add(9,9,1);sw(9,8,36)
    sw(18,8,0);add(9,5,end-start);sw(9,8,4)
    sw(5,8,24);lw(9,8,8);add(9,9,1);sw(9,8,8);li(5,"overlay")
    go("exit")
    label("close_fail");lw(4,29,80);call(0x08964ac0)
    label("io_fail");lw(5,29,68);li(8,"state");lw(9,8,32);add(9,9,1);sw(9,8,32)
    label("exit")
    lw(9,29,72);emit(alu(17,0,9,0))
    lw(9,29,76);emit(alu(19,0,9,0))
    for i,r in enumerate(regs):lw(r,29,4*i)
    add(29,29,96);emit(jump(SITE+8));emit(0x3c030001)
    labels["state"]=(CAVE+4*len(code)+15)&~15
    labels["overlay"]=labels["state"]+48
    labels["overlay_end"]=labels["overlay"]+len(overlay)
    labels["record"]=(labels["overlay_end"]+15)&~15
    labels["path"]=labels["record"]+len(body)
    for i,op,rs,rt,s in fix:code[i]=ins(op,rt,rs,(labels[s]-(CAVE+4*i+4))//4)
    for i,r,s in rel:
        v=labels[s];code[i]=ins(15,r,0,v>>16);code[i+1]=ins(13,r,r,v)
    payload=struct.pack("<%dI"%len(code),*code)
    payload+=bytes(labels["state"]-CAVE-len(payload))+struct.pack("<12I",0,0,0,0,0,0,0,0x52433142,0,0,0,0)+bytes(len(overlay))
    payload+=bytes(labels["record"]-CAVE-len(payload))+body+PATH
    a=bytearray(b);fo=(len(a)+15)&~15;a.extend(bytes(fo-len(a)));a.extend(payload)
    newph=(len(a)+15)&~15;a.extend(bytes(newph-len(a)));a.extend(b[ph:ph+32])
    a.extend(struct.pack("<8I",1,fo,CAVE,0,len(payload),len(payload),7,16))
    struct.pack_into("<I",a,28,newph);struct.pack_into("<H",a,44,2)
    a[off:off+8]=struct.pack("<II",jump(CAVE),0)
    need(len(a)<=BANK,"bank overlaps ELF metadata")
    a.extend(bytes(BANK-len(a)));a.extend(overlay)
    return bytes(a),{"bank_offset":BANK,"bank_fnv1a":hex(fnv(overlay)),"state":hex(labels["state"]),"overlay":hex(labels["overlay"]),"overlay_end":hex(labels["overlay_end"]),"resident_bytes":len(payload),"source_span":[start,end],"source_bytes":len(old),"overlay_bytes":len(overlay),"original_terminal":body[end],"overlay_sha256":sha(overlay),"elf_sha256":sha(a)}
def build(iso,elf,out):
    need(fsha(iso)==ISO,"original ISO")
    need(not out.exists(),"output exists")
    a,q=build_elf(elf.read_bytes(),record(iso))
    pos=iso.stat().st_size;need(pos%2048==0,"ISO alignment")
    lba=pos//2048;volume=(pos+len(a)+2047)//2048
    try:
        shutil.copyfile(iso,out)
        with out.open("r+b") as f:
            f.seek(pos);f.write(a);f.write(bytes(volume*2048-pos-len(a)))
            f.seek(49304+2);f.write(struct.pack("<I",lba)+struct.pack(">I",lba))
            f.seek(49304+10);f.write(struct.pack("<I",len(a))+struct.pack(">I",len(a)))
            f.seek(16*2048+80);f.write(struct.pack("<I",volume)+struct.pack(">I",volume))
        q["iso_sha256"]=fsha(out)
    except BaseException:
        out.unlink(missing_ok=True);raise
    return q
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("iso","elf","output"):p.add_argument(n,type=P)
    p.add_argument("--diagnostic",action="store_true",required=True)
    x=p.parse_args();print(json.dumps(build(x.iso,x.elf,x.output),indent=2))
