#!/usr/bin/env python3
"""RC10F bucket-indexed exact-match disk cursor diagnostic.
Read a bounded bank entry from the EBOOT tail, validate and resume the native cursor.
No commercial data shipped; fixture derived from the user's original ISO.
"""
import argparse,hashlib,json,pathlib,struct,shutil
P=pathlib.Path
ISO="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
ELF="630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77"
RECORD="9e4557f3ce1a57b0d696047b7eaddf44b06c479016471430830fe2bc0e5653b7"
BASE=0x08804000; SITE=0x08891574; CAVE=0x08d41000
BANK=0x240000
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
def build_elf(b,records):
    need(sha(b)==ELF,"original ELF pin")
    off=SITE-BASE+0x54
    need(b[off:off+8]==bytes.fromhex("b0d2658c0100033c"),"site")
    ph=struct.unpack_from("<I",b,28)[0]
    need(ph==52 and struct.unpack_from("<H",b,44)[0]==1,"headers")
    need(struct.unpack_from("<8I",b,ph)==(1,0x54,BASE,0x1612e0,0x188eb0,0x53b800,7,16),"segment")
    count=sum(len(e) for _,e in records)
    need(1<=count<=16384,"entry count")
    capacity=2048;bank=bytearray();table=bytearray();record_data=bytearray();seen=set();buckets=[[] for _ in range(256)]
    for body,entries in records:
        need(0<len(body)<=32767 and body not in seen,"duplicate or oversized record")
        seen.add(body);ro=len(record_data);record_data.extend(body);last=0
        for start,end,term,overlay in entries:
            need(last<=start<end<len(body) and body[start]==1 and body[end-1]==0 and body[end]==term and term in (2,3,9),"span")
            need(0<len(overlay)<=capacity and overlay[0]==1 and overlay[-1]==0,"payload")
            # Validate F0 rows, page breaks and native byte bounds.
            pages=overlay.split(b"\0\x02")
            if term==9:need(len(pages)==1+body[start:end].count(b"\0\x02"),"special terminal page count")
            for page in pages:
                rows=(page if page.endswith(b"\0") else page+b"\0").split(b"\0")[:-1]
                need(1<=len(rows)<=3,"page rows")
                for row in rows:
                    need(row[:1]==b"\x01" and 2<=len(row)-1<=100 and (len(row)-1)%2==0 and all(row[i]==0xf0 and 0x40<=row[i+1]<=0xfc and row[i+1]!=0x7f for i in range(1,len(row),2)),"row encoding")
            need(start+2<end,"index prefix")
            buckets[body[start+1]^body[start+2]].append(struct.pack("<8I",start,end-start,BANK+len(bank),len(overlay),fnv(overlay),term,ro,len(body)))
            bank.extend(overlay);last=end
    index=bytearray()
    for bucket in buckets:
        index.extend(struct.pack("<I",len(table)));table.extend(b"".join(bucket))
    index.extend(struct.pack("<I",len(table)))
    need(len(table)==32*count,"index coverage")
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
    lw(10,8,40)
    br(5,5,10,"active_other")
    lw(5,8,4);sw(0,8,0);sw(5,8,16)
    lw(9,8,12);add(9,9,1);sw(9,8,12);go("exit")
    label("active_other")
    # If the native cursor has left the overlay, never restore stale state.
    li(11,"overlay");emit(alu(43,12,5,11));br(5,12,0,"cancel")
    emit(alu(43,12,5,10));br(5,12,0,"exit")
    label("cancel");sw(0,8,0);lw(9,8,20);add(9,9,1);sw(9,8,20);go("exit")
    label("lookup")
    # Multiple records, each with exact identity before I/O.
    li(9,0x08800000);emit(alu(43,10,5,9));br(5,10,0,"exit")
    li(9,0x09fffffe);emit(alu(43,10,5,9));br(4,10,0,"exit")
    lbu(9,5);add(10,0,1);br(5,9,10,"exit")
    # Two native prefix bytes select one bucket; full-record comparison remains mandatory.
    lbu(9,5,1);lbu(10,5,2);emit(alu(38,9,9,10))
    emit((9<<16)|(9<<11)|(2<<6)) # sll t1,t1,2
    li(10,"index");emit(alu(33,10,10,9));lw(9,10,0);lw(11,10,4)
    li(15,"table");emit(alu(33,11,15,11));sw(11,29,92)
    emit(alu(33,15,15,9))
    label("entry")
    lw(9,29,92);br(4,15,9,"exit")
    lw(14,15,0);emit(alu(35,9,5,14)) # original record base
    li(10,0x08800000);emit(alu(43,12,9,10));br(5,12,0,"next")
    lw(11,15,28);li(10,0x0a000000);emit(alu(35,10,10,11));add(10,10,1);emit(alu(43,12,9,10));br(4,12,0,"next")
    li(10,"record");lw(12,15,24);emit(alu(33,10,10,12))
    label("compare");lbu(12,9);lbu(13,10);br(5,12,13,"next")
    add(9,9,1);add(10,10,1);add(11,11,-1);br(5,11,0,"compare")
    sw(15,29,88);go("matched")
    label("next");add(15,15,32);go("entry")
    label("matched")
    # Bounded file I/O, same PSP import stubs and seek ABI as RC08.
    # Commit owner/resume only after successful read and integrity check.
    def call(addr):emit(0x0c000000|((addr>>2)&0x3ffffff));emit(0)
    li(4,"path");add(5,0,1);mov(6,0);call(0x08964af0);br(1,2,0,"io_fail")
    sw(2,29,80);mov(4,2);lw(15,29,88);lw(6,15,8);mov(7,0);mov(5,0);mov(8,0)
    call(0x08964af8);lw(15,29,88);lw(9,15,8);br(5,2,9,"close_fail");br(5,3,0,"close_fail")
    lw(4,29,80);li(5,"overlay");lw(15,29,88);lw(6,15,12);call(0x08964aa8);sw(2,29,84)
    lw(4,29,80);call(0x08964ac0);br(5,2,0,"io_fail")
    lw(9,29,84);lw(15,29,88);lw(10,15,12);br(5,9,10,"io_fail")
    li(9,"overlay");lw(10,15,12);li(11,2166136261);li(12,16777619)
    label("checksum");lbu(13,9);emit(alu(38,11,11,13))
    emit(alu(25,0,11,12));emit(alu(18,11,0,0))
    add(9,9,1);add(10,10,-1);br(5,10,0,"checksum")
    lw(12,15,16);br(5,11,12,"io_fail")
    lw(5,29,68);li(8,"state")
    lw(9,8,36);add(9,9,1);sw(9,8,36)
    sw(18,8,0);lw(9,15,4);emit(alu(33,9,5,9));sw(9,8,4)
    li(9,"overlay");lw(10,15,12);emit(alu(33,9,9,10));sw(9,8,40)
    lw(9,15,0);sw(9,8,44)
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
    labels["overlay_end"]=labels["overlay"]+capacity
    labels["table"]=labels["overlay_end"];labels["table_end"]=labels["table"]+len(table)
    labels["index"]=labels["table_end"];labels["record"]=labels["index"]+len(index);labels["path"]=labels["record"]+len(record_data)
    for i,op,rs,rt,s in fix:code[i]=ins(op,rt,rs,(labels[s]-(CAVE+4*i+4))//4)
    for i,r,s in rel:
        v=labels[s];code[i]=ins(15,r,0,v>>16);code[i+1]=ins(13,r,r,v)
    payload=struct.pack("<%dI"%len(code),*code)
    payload+=bytes(labels["state"]-CAVE-len(payload))+struct.pack("<12I",0,0,0,0,0,0,0,0x52433146,0,0,0,0)+bytes(capacity)+table+index
    payload+=bytes(labels["record"]-CAVE-len(payload))+record_data+PATH
    a=bytearray(b);fo=(len(a)+15)&~15;a.extend(bytes(fo-len(a)));a.extend(payload)
    newph=(len(a)+15)&~15;a.extend(bytes(newph-len(a)));a.extend(b[ph:ph+32])
    a.extend(struct.pack("<8I",1,fo,CAVE,0,len(payload),len(payload),7,16))
    struct.pack_into("<I",a,28,newph);struct.pack_into("<H",a,44,2)
    a[off:off+8]=struct.pack("<II",jump(CAVE),0)
    need(len(a)<=BANK,"bank overlaps ELF metadata")
    a.extend(bytes(BANK-len(a)));a.extend(bank)
    return bytes(a),{"bank_offset":BANK,"bank_bytes":len(bank),"bank_sha256":sha(bank),"state":hex(labels["state"]),"overlay":hex(labels["overlay"]),"capacity":capacity,"resident_bytes":len(payload),"entries":count,"bucket_count":256,"nonempty_buckets":sum(bool(x) for x in buckets),"max_bucket_entries":max(map(len,buckets)),"index_bytes":len(index),"records":len(records),"record_identity_bytes":len(record_data),"elf_sha256":sha(a)}
