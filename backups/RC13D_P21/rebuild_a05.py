#!/usr/bin/env python3
"""P21 A05: music title measurement and local fit, on exact A04.
Experimental. No change to music strings, item names or other renderer calls.
"""
import argparse, hashlib, pathlib, shutil, struct, subprocess, tempfile
BASE="7547b121460745b451483e1f42b71e9b48e0d1c815ae06595264564d260cc6f1"
TARGET="ef15875777fb1bd072e275b56ba25a7417f7c2538b0e1df36b068cc56655f5c3"
OLD_ELF="13c1890c80a87075f41259d4b5c6dcacb4ac3e6686a614230e2f0f6c2ddf9cdf"
NEW_ELF="d4f1c8423eb30b5ecc641c0e536af97e55a86991aaeb065cba64cede825f5478"
EOFF=859052032;SIZE_FIELD=49314;SIZE=862769152
PATCHES=((0x11d514,0x0e2448a0,0x0e3519c8),(0x11d4e8,0x0a22a138,0x0a3519f7),(0x11dd04,0x0e22a138,0x0e3519f7),(0x11d938,0x24040197,0x2404017e))
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
ASM=r"""
.set noreorder
.set noat
.text
.globl music_width
.globl music_fit
music_width:
 # Only exact music bank tokens 1077 and 1078. Byte reads are safe for unaligned strings.
 lbu $t0,0($a0)
 li $t1,126
 bne $t0,$t1,direct
 nop
 lbu $t0,1($a0)
 li $t1,64
 bne $t0,$t1,direct
 nop
 lbu $t0,2($a0)
 li $t1,49
 bne $t0,$t1,direct
 nop
 lbu $t0,3($a0)
 li $t1,48
 bne $t0,$t1,direct
 nop
 lbu $t0,4($a0)
 li $t1,55
 bne $t0,$t1,direct
 nop
 lbu $t2,5($a0)
 li $t1,55
 beq $t2,$t1,tail
 nop
 li $t1,56
 bne $t2,$t1,direct
 nop
tail:
 lbu $t0,6($a0)
 li $t1,64
 bne $t0,$t1,direct
 nop
 lbu $t0,7($a0)
 li $t1,126
 bne $t0,$t1,direct
 nop
 lbu $t0,8($a0)
 bnez $t0,direct
 nop
 li $t1,55
 beq $t2,$t1,w1077
 nop
 jr $ra
 li $v0,316
w1077:
 jr $ra
 li $v0,325
direct:
 j 0x08912280
 nop

music_fit:
 # For the two right-column title render paths only. Preserve argument registers
 # and FPU scale. Horizontal compression only when actual width exceeds 245 px.
 addiu $sp,$sp,-48
 sw $ra,44($sp)
 sw $a0,0($sp)
 sw $a1,4($sp)
 sw $a2,8($sp)
 sw $a3,12($sp)
 sw $t0,16($sp)
 sw $t1,20($sp)
 sw $t2,24($sp)
 swc1 $f12,28($sp)
 swc1 $f13,32($sp)
 jal music_width
 move $a0,$t0
 sltiu $t0,$v0,246
 bnez $t0,restore
 nop
 lui $t1,0x3f40
 sw $t1,28($sp)
restore:
 lw $a0,0($sp)
 lw $a1,4($sp)
 lw $a2,8($sp)
 lw $a3,12($sp)
 lw $t0,16($sp)
 lw $t1,20($sp)
 lw $t2,24($sp)
 lwc1 $f12,28($sp)
 lwc1 $f13,32($sp)
 lw $ra,44($sp)
 j 0x088a84e0
 addiu $sp,$sp,48
"""
def compile_helper(w):
    s=w/"music_fit.s";obj=w/"music_fit.o";elf=w/"music_fit.elf";bin=w/"music_fit.bin"
    s.write_text(ASM)
    for cmd in (["clang","--target=mipsel-none-elf","-march=mips2","-modd-spreg","-mno-abicalls","-fno-pic","-c",str(s),"-o",str(obj)],["ld.lld","-m","elf32ltsmip","-Ttext=0x8d46718","-e","music_width",str(obj),"-o",str(elf)],["llvm-objcopy","-O","binary","--only-section=.text",str(elf),str(bin)]):
        subprocess.run(cmd,check=True)
    b=bin.read_bytes();assert len(b)==308 and sha(b)=="317a6db3c33b2505897398d6df39b8df51d2e7c9d997cafa0c3f6a22abb7aae5"
    return b
def patch_elf(e,blob):
    assert len(e)==3716128 and sha(e)==OLD_ELF
    off=struct.unpack_from("<I",e,28)[0]
    ph=[struct.unpack_from("<8I",e,off+i*32) for i in range(4)]
    assert ph[-1]==(1,3713152,148134912,0,2840,2840,5,16)
    end=ph[-1][1]+ph[-1][4];va=ph[-1][2]+ph[-1][4];assert end==0x38b398 and va==0x8d46718
    b=bytearray(e)
    for pos,old,new in PATCHES:
        assert struct.unpack_from("<I",b,pos)[0]==old
        struct.pack_into("<I",b,pos,new)
    headers=bytearray(e[off:off+128]);size=ph[-1][4]+8+len(blob)
    struct.pack_into("<II",headers,112,size,size)
    b=b[:end]+bytes(8)+blob;newph=(len(b)+15)&~15
    b.extend(bytes(newph-len(b)));b.extend(headers);struct.pack_into("<I",b,28,newph)
    assert len(b)==3716448 and sha(b)==NEW_ELF and EOFF+len(b)<=SIZE
    return bytes(b)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("a04",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();assert not a.output.exists() and a.a04.stat().st_size==SIZE and fsha(a.a04)==BASE
    with a.a04.open("rb") as f:
        f.seek(EOFF);e=f.read(3716128)
        f.seek(SIZE_FIELD);assert f.read(8)==struct.pack("<I",len(e))+struct.pack(">I",len(e))
    with tempfile.TemporaryDirectory() as d:out=patch_elf(e,compile_helper(pathlib.Path(d)))
    tmp=a.output.with_name(a.output.name+".partial");assert not tmp.exists()
    try:
        shutil.copyfile(a.a04,tmp)
        with tmp.open("r+b") as f:
            f.seek(EOFF);f.write(out)
            f.seek(SIZE_FIELD);f.write(struct.pack("<I",len(out))+struct.pack(">I",len(out)))
        assert tmp.stat().st_size==SIZE and fsha(tmp)==TARGET;tmp.rename(a.output)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    print(TARGET)
if __name__=="__main__":main()
