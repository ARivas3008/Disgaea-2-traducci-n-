#!/usr/bin/env python3
"""A08L: retain the A08K pages in the nonresident EBOOT file, load one via native PSP I/O.
Input exact A08J cumulative VCDIFF. Requires LLVM MIPS tools. No game binaries embedded.
"""
import argparse, hashlib, pathlib, re, runpy, struct, subprocess, tempfile
HERE=pathlib.Path(__file__).resolve().parent
K=runpy.run_path(str(HERE/"build_a08k_shop_pages.py"))
B=K["B"]; I=K["I"]
BASE=K["BASE"]; ELF0=K["ELF0"]
ELF1="1f5d32759807335e8b4e64f6ddd664e8853c0ce30c548ad51ff7e3e07374b680"
HELPER="70889ba426035ce848c0219ad2224cc8ae56f8f678d03b2002ba0f2c619a2022"
BANK_SHA="f1e57954f555ee9027c940a600116cb7f3003f8fe3d35f8a3cd37c61a0d03c02"
TARGET="d1989fe5d41702664c6c465399d5bb27617e104c421972d1c8434c00da165d8f"
OFF=859052032; SIZE=862771200; NEWSIZE=862797824; BANK_OFF=0x38d000
def req(x,msg):
    if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def both(n):return struct.pack("<I",n)+struct.pack(">I",n)
OLD="""lw $t0,8($v0)
 b draw
 nop
first_page:
 lw $t0,4($v0)
draw:
 j 0x088a84e0
 nop"""
NEW="""li $t8,112
 b get_page
 nop
first_page:
 move $t8,$zero
get_page:
 la $t3,page_table
 subu $t3,$v0,$t3
 sll $t4,$t3,7
 sll $t5,$t3,4
 subu $t4,$t4,$t5
 addu $t8,$t8,$t4
 li $t3,0x38d000
 addu $t8,$t8,$t3
 la $t3,page_cache
 lw $t4,0($t3)
 beq $t4,$t8,cached_page
 nop
 addiu $sp,$sp,-112
 sw $ra,108($sp)
 sw $s0,104($sp)
 sw $s1,100($sp)
 sw $s2,96($sp)
 sw $a0,16($sp)
 sw $a1,20($sp)
 sw $a2,24($sp)
 sw $a3,28($sp)
 sw $t0,32($sp)
 sw $t1,36($sp)
 sw $t2,40($sp)
 sw $t9,44($sp)
 swc1 $f12,48($sp)
 swc1 $f13,52($sp)
 sw $t8,56($sp)
 move $s0,$t3
 move $s1,$t8
 sw $zero,0($s0)
 li $a0,0x8d44ba4
 li $a1,1
 jal 0x08964af0
 move $a2,$zero
 bltz $v0,io_fail
 nop
 move $s2,$v0
 move $a0,$s2
 move $a1,$zero
 move $a2,$s1
 move $a3,$zero
 jal 0x08964af8
 move $t0,$zero
 bltz $v0,close_fail
 nop
 move $a0,$s2
 addiu $a1,$s0,4
 jal 0x08964aa8
 li $a2,112
 sw $v0,60($sp)
 jal 0x08964ac0
 move $a0,$s2
 lw $t3,60($sp)
 li $t4,112
 bne $t3,$t4,io_fail
 nop
 lbu $t3,115($s0)
 bnez $t3,io_fail
 nop
 sw $s1,0($s0)
 b restore_io
 nop
close_fail:
 jal 0x08964ac0
 move $a0,$s2
io_fail:
 sw $zero,0($s0)
restore_io:
 lw $t3,0($s0)
 lw $a0,16($sp)
 lw $a1,20($sp)
 lw $a2,24($sp)
 lw $a3,28($sp)
 lw $t0,32($sp)
 lw $t1,36($sp)
 lw $t2,40($sp)
 lw $t9,44($sp)
 lwc1 $f12,48($sp)
 lwc1 $f13,52($sp)
 lw $s2,96($sp)
 lw $s1,100($sp)
 lw $s0,104($sp)
 lw $ra,108($sp)
 addiu $sp,$sp,112
 beqz $t3,fallback
 nop
 la $t3,page_cache
cached_page:
 addiu $t0,$t3,4
 j 0x088a84e0
 nop"""
def material(e,ph):
    a=K["make_asm"](e,ph)
    rows={}
    for m in re.finditer(r"(?m)^page_(\d+)_(1|2):\n \.byte ([0-9,]+)$",a):
        key=tuple(map(int,m.group(1,2)))
        req(key not in rows,"duplicate page")
        rows[key]=bytes(map(int,m.group(3).split(",")))
    ids=sorted({i for i,j in rows})
    req(len(ids)==98 and len(rows)==196,"page inventory")
    req(all(0<len(b)<=112 and b[-1]==0 and 0 not in b[:-1] for b in rows.values()),"page record")
    bank=b"".join(rows[i,j].ljust(112,b"\0") for i in ids for j in (1,2))
    req(len(bank)==21952 and sha(bank)==BANK_SHA,"bank identity")
    a=a[:a.index("page_table:")+len("page_table:")]
    req(a.count(OLD)==1,"render preimage")
    a=a.replace(OLD,NEW).replace("lw $t6,0($v0)","lhu $t6,0($v0)").replace("addiu $v0,$v0,12","addiu $v0,$v0,2")
    a=a.replace("page_table:","page_cache:\n .word 0\n .space 112\npage_table:\n .2byte "+",".join(map(str,ids))+"\n")
    with tempfile.TemporaryDirectory() as td:
        p=pathlib.Path(td);s=p/"shop.s";o=p/"shop.o";elf=p/"shop.elf";b=p/"shop.bin"
        s.write_text(a)
        for cmd in (["clang","--target=mipsel-none-elf","-march=mips2","-modd-spreg","-mno-abicalls","-fno-pic","-c",str(s),"-o",str(o)],
        ["ld.lld","-m","elf32ltsmip","-Ttext=0x8d46cc0","-e","shop_input",str(o),"-o",str(elf)],
        ["llvm-objcopy","-O","binary","--only-section=.text",str(elf),str(b)]):
            subprocess.run(cmd,check=True)
        blob=b.read_bytes()
    req(len(blob)==1448 and sha(blob)==HELPER,"helper identity")
    return blob,bank
def build(base,out):
    req(not out.exists() and sha(base.read_bytes())==BASE,"base/output")
    seq=I["mapping"](base)
    e=K["literal"](seq,OFF,3717568);req(sha(e)==ELF0,"EBOOT")
    phoff=struct.unpack_from("<I",e,28)[0];ph=[struct.unpack_from("<8I",e,phoff+32*i) for i in range(4)]
    req(ph[-1]==(1,3713152,148134912,0,4284,4284,5,16),"segment")
    blob,bank=material(e,ph)
    new=bytearray(e)
    for addr,old,dest in ((0x891830c,0x0e214b18,0x8d46cc0),(0x890f6e4,0x0e351a18,0x8d46e5c)):
        off=next(fo+addr-v for _,fo,v,_,sz,*_ in ph if v<=addr<v+sz)
        req(struct.unpack_from("<I",new,off)[0]==old,"hook")
        struct.pack_into("<I",new,off,0x0c000000|(dest>>2&0x3ffffff))
    end=ph[-1][1]+ph[-1][4];pad=0x8d46cc0-(ph[-1][2]+ph[-1][4])
    headers=bytearray(e[phoff:phoff+128]);sz=ph[-1][4]+pad+len(blob)
    req(sz==5736,"resident size")
    struct.pack_into("<III",headers,112,sz,sz,7)
    new=new[:end]+bytes(pad)+blob
    newph=(len(new)+15)&~15;new.extend(bytes(newph-len(new)));new.extend(headers);struct.pack_into("<I",new,28,newph)
    req(len(new)<=BANK_OFF,"nonresident bank overlap")
    new.extend(bytes(BANK_OFF-len(new)));new.extend(bank)
    req(len(new)==3745216 and sha(new)==ELF1,"EBOOT output")
    req(K["literal"](seq,49314,8)==both(len(e)) and K["literal"](seq,32848,8)==both(SIZE//2048),"ISO9660")
    newseq=B["normalized"](B["writeops"](B["writeops"](B["writeops"](seq,OFF,[bytes(new)+bytes(NEWSIZE-OFF-len(new))]),49314,[both(len(new))]),32848,[both(NEWSIZE//2048)]))
    for lo,hi in ((0,32848),(32856,49314),(49322,OFF)):
        req(B["normalized"](B["sliceops"](seq,lo,hi-lo))==B["normalized"](B["sliceops"](newseq,lo,hi-lo)),"unrelated mapping")
    temp=out.with_name(out.name+".partial")
    try:
        with temp.open("xb") as f:
            f.write(b"\xd6\xc3\xc4\0\0")
            for w in B["windows"](newseq):f.write(B["window_bytes"](w))
        B["verify_mapping"](temp,854360064,NEWSIZE,newseq)
        req(sha(temp.read_bytes())==TARGET,"patch identity")
        temp.rename(out)
    except BaseException:
        temp.unlink(missing_ok=True);raise
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();build(a.base,a.output)
