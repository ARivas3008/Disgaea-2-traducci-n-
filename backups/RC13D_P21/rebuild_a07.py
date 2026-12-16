#!/usr/bin/env python3
"""P21 A07: adapt item descriptions in the original bottom bar only.
Requires exact A06 and LLVM. Preserves all item text/name data.
"""
import argparse, hashlib, pathlib, re, struct, shutil, subprocess, tempfile, runpy
R=runpy.run_path(str(pathlib.Path(__file__).resolve().parent.parent/"RC13D_P20"/"rebuild.py"))
BASE="4300a1e4e0a2f5907d5f814051be0bedc64e8ebadbedd47aaa420a579666605b"
TARGET="e01cacafe1f073b6f2022284d060610ae11a661ba2d9989ed0b13bb28e64ac6b"
ELF_BEFORE="d4f1c8423eb30b5ecc641c0e536af97e55a86991aaeb065cba64cede825f5478"
ELF_AFTER="287916808d721df57d0d49df58470a16c421cd7e43e34fd48d39fdcbc07e96ad"
HELPER_SHA="b958abf9e88687ccc5b0379478c9c930947a2bc47b177e967df107542f8ffbe2"
EOFF=859052032;SIZE=862769152;VA=0x8d46860
ASM=r"""
.set noreorder
.set noat
.text
.globl item_desc_fit
item_desc_fit:
 lbu $t3,0($t0)
 li $t4,126
 bne $t3,$t4,done
 nop
 lbu $t3,1($t0)
 li $t4,64
 bne $t3,$t4,done
 nop
 addiu $t3,$t0,2
 li $t4,4
 move $t5,$zero
digits:
 lbu $t6,0($t3)
 addiu $t6,$t6,-48
 sltiu $t7,$t6,10
 beqz $t7,done
 sll $t7,$t5,3
 sll $t5,$t5,1
 addu $t5,$t5,$t7
 addu $t5,$t5,$t6
 addiu $t4,$t4,-1
 bnez $t4,digits
 addiu $t3,$t3,1
 lbu $t6,0($t3)
 li $t4,64
 bne $t6,$t4,done
 nop
 lbu $t6,1($t3)
 li $t4,126
 bne $t6,$t4,done
 nop
 lbu $t6,2($t3)
 bnez $t6,done
 nop
 la $t3,table
 li $t4,98
lookup:
 lhu $t6,0($t3)
 beq $t6,$t5,found
 nop
 addiu $t4,$t4,-1
 bnez $t4,lookup
 addiu $t3,$t3,4
 b done
 nop
found:
 lhu $t6,2($t3)
 addiu $t6,$t6,-32
 sll $t6,$t6,18
 lui $t7,0x3f00
 or $t6,$t6,$t7
 mtc1 $t6,$f12
done:
 j 0x088a84e0
 nop
.align 2
table:
"""
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def measure(e,ph,b):
    def va(addr,n):
        for _,fo,v,_,sz,*_ in ph:
            if v<=addr and addr+n<=v+sz:return e[fo+addr-v:fo+addr-v+n]
        raise ValueError(hex(addr))
    gm=va(0x8d43840,0x200);wt=va(0x8912350,0x50);km=va(0x8d43a40,0x2000)
    x=prev=i=0
    while i<len(b):
        c=b[i];i+=1
        if c<128:idx=glyph=c
        else:
            d=b[i];i+=1
            if c==0xf0 and 0x40<=d<0x5c:idx=0x100+d;glyph=d+0x40
            else:
                x+=15;prev=0
                if c==0x82 and 0x4f<=d<=0x58:x-=2+(3 if d==0x50 else 0)
                if c==0x81 and d==0x40:x-=13
                if c==0x81 and d==0x93:x-=1
                continue
        g=gm[idx];q=wt[glyph//2];width=(q>>(4*(glyph&1)))&15
        z=km[prev*32+g//4];x+=width-((z>>(2*(g&3)))&3);prev=g
    return x
def audit(e,ph,mitem):
    assert len(mitem)==72976 and struct.unpack_from("<II",mitem)==(608,608)
    records=[];scales={}
    for i in range(608):
        p=8+i*120
        raw=mitem[p+21:p+80].split(b"\0")[0];m=re.fullmatch(rb"~@([0-9]{4})@~",raw)
        ident=int(m.group(1)) if m else None
        text=raw if ident is None else e[0x18f000+112*ident:0x18f000+112*(ident+1)].split(b"\0")[0]
        width=measure(e,ph,text)
        if width>420:
            assert ident is not None
            scales[ident]=420*64//width
        records.append((raw,width,ident))
    assert len(scales)==98 and min(scales.values())==45 and max(scales.values())==63
    assert sum(w>420 for _,w,_ in records)==111
    assert max(w for _,w,_ in records)==594
    assert records[324]==(b"~@0863@~",475,863)
    return records,scales
def compile_helper(scales,w):
    s=w/"item_desc_fit.s";o=w/"item_desc_fit.o";e=w/"item_desc_fit.elf";b=w/"item_desc_fit.bin"
    s.write_text(ASM+"".join(f" .2byte {i},{k}\n" for i,k in sorted(scales.items())))
    for cmd in (["clang","--target=mipsel-none-elf","-march=mips2","-modd-spreg","-mno-abicalls","-fno-pic","-c",str(s),"-o",str(o)],["ld.lld","-m","elf32ltsmip","-Ttext=0x8d46860","-e","item_desc_fit",str(o),"-o",str(e)],["llvm-objcopy","-O","binary","--only-section=.text",str(e),str(b)]):
        subprocess.run(cmd,check=True)
    out=b.read_bytes();assert len(out)==600 and sha(out)==HELPER_SHA
    return out
def sim(blob,raw):
    pc=VA;target=0x88a84e0;ptr=0x09010003
    memory={pc+i:x for i,x in enumerate(blob)}
    memory.update({ptr+i:x for i,x in enumerate(raw+b"\0")})
    g=[(0x12345678+i)&0xffffffff for i in range(32)];g[0]=0;g[8]=ptr;g[29]=0x09ff0000;g[31]=0x09000000
    fp=[0x3f800000]*32;before=g.copy();pending=None
    def load(a,n):return sum(memory[a+i]<<(8*i) for i in range(n))
    for _ in range(1200):
        if pc==target:break
        word=load(pc,4);op=word>>26;rs=word>>21&31;rt=word>>16&31;rd=word>>11&31;sh=word>>6&31;fn=word&63;imm=word&65535;si=imm if imm<32768 else imm-65536
        a,b=g[rs],g[rt];nxt=None
        if op==0:
            if fn==0:g[rd]=b<<sh
            elif fn==0x21:g[rd]=a+b
            elif fn==0x25:g[rd]=a|b
            else:raise ValueError(hex(word))
        elif op==2:nxt=((pc+4)&0xf0000000)|((word&0x3ffffff)<<2)
        elif op in (4,5):nxt=pc+4+4*si if ((a==b)==(op==4)) else pc+8
        elif op==9:g[rt]=a+si
        elif op==11:g[rt]=int(a<(si&0xffffffff))
        elif op==15:g[rt]=imm<<16
        elif op in (0x24,0x25):g[rt]=load((a+si)&0xffffffff,1 if op==0x24 else 2)
        elif op==17 and rs==4:fp[rd]=b
        else:raise ValueError(hex(word))
        g=[x&0xffffffff for x in g];g[0]=0
        if pending is not None:
            assert nxt is None;pc=pending;pending=None
        else:pc+=4;pending=nxt
    else:raise ValueError("timeout")
    assert g[4:11]==before[4:11] and g[16:32]==before[16:32] and fp[13]==0x3f800000
    return struct.unpack("<f",struct.pack("<I",fp[12]))[0]
def patch(e,mitem):
    assert len(e)==3716448 and sha(e)==ELF_BEFORE
    phoff=struct.unpack_from("<I",e,28)[0];ph=[struct.unpack_from("<8I",e,phoff+i*32) for i in range(4)]
    assert ph[-1]==(1,3713152,148134912,0,3156,3156,5,16)
    records,scales=audit(e,ph,mitem)
    with tempfile.TemporaryDirectory() as d:blob=compile_helper(scales,pathlib.Path(d))
    for raw,w,ident in records:
        actual=sim(blob,raw)
        assert actual==scales.get(ident,64)/64 and w*actual<=420
    for bad in (b"",b"~",b"~@",b"~@0",b"~@0649",b"~@0649@",b"~@0649@~x",b"~@0x49@~",b"~@9999@~",b"no marker"):
        assert sim(blob,bad)==1
    end=ph[-1][1]+ph[-1][4];assert end==0x38b4d4
    headers=bytearray(e[phoff:phoff+128]);out=bytearray(e)
    assert struct.unpack_from("<I",out,0x10b738)[0]==0x0e22a138
    struct.pack_into("<I",out,0x10b738,0x0e351a18)
    size=ph[-1][4]+12+len(blob);struct.pack_into("<II",headers,112,size,size)
    out=out[:end]+bytes(12)+blob;newph=(len(out)+15)&~15
    out.extend(bytes(newph-len(out)));out.extend(headers);struct.pack_into("<I",out,28,newph)
    assert len(out)==3717056 and EOFF+len(out)<=SIZE and sha(out)==ELF_AFTER
    print("608 description and 10 malformed-marker simulations PASS; native renderer not emulated")
    return bytes(out)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("a06",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();assert not a.output.exists() and fsha(a.a06)==BASE
    with a.a06.open("rb") as f:
        f.seek(EOFF);e=f.read(3716448)
        f.seek(49314);assert f.read(8)==struct.pack("<I",len(e))+struct.pack(">I",len(e))
        f.seek(52920);n=struct.unpack("<I",f.read(4))[0]
        f.seek(511639552);mitem=R["inner"](R["decode"](f.read(n)))["mitem.dat"]
    out=patch(e,mitem);tmp=a.output.with_name(a.output.name+".partial");assert not tmp.exists()
    try:
        shutil.copyfile(a.a06,tmp)
        with tmp.open("r+b") as f:
            f.seek(EOFF);f.write(out)
            f.seek(49314);f.write(struct.pack("<I",len(out))+struct.pack(">I",len(out)))
        assert tmp.stat().st_size==SIZE and fsha(tmp)==TARGET;tmp.rename(a.output)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    print(TARGET)
if __name__=="__main__":main()
