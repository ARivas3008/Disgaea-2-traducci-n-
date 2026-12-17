#!/usr/bin/env python3
"""Reproduce experimental A08K from exact A08J VCDIFF. Requires LLVM MIPS tools.
No copyrighted game binary is included. Only the purchase-list consumer is changed.
"""
import argparse, hashlib, pathlib, runpy, struct, subprocess, tempfile
HERE=pathlib.Path(__file__).resolve().parent
B=runpy.run_path(str(HERE/"build_full_xdelta.py"))
I=runpy.run_path(str(HERE/"build_a08i_banner_control.py"))
A=runpy.run_path(str(HERE/"rebuild_a07.py"))
BASE="68c3ed201cdd3ecc9861ad7c79a54ce18f0662cd748dcc93d2b8e3edf0e4215f"
TARGET="c7644a3fbd8fa177487d91b4108a7298347dcb40fb932eeae350d91e2abac461"
ELF0="b940303efed06d50d8f9a0680e6e98cb909d4c57035d19a361f6f0258412992c"
ELF1="93ae2d983447e472b6010106d803a7a61d4d20ddd94144e78b13e9a5a03d7718"
BLOB="8bcdf439a59c31d900a0cfc75a410121f38f9ed4fbd364cf10f65148435c3d00"
OFF=859052032;SIZE=862771200;NEWSIZE=862789632
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def both(n):return struct.pack("<I",n)+struct.pack(">I",n)
def literal(seq,off,n):
    q=B["sliceops"](seq,off,n);req(all(isinstance(x,bytes) for x in q),"nonliteral range")
    return b"".join(q)
def make_asm(e,ph):
    def va(addr,n):
        for _,fo,v,_,sz,*_ in ph:
            if v<=addr and addr+n<=v+sz:return e[fo+addr-v:fo+addr-v+n]
        raise ValueError(hex(addr))
    pairs=list(struct.iter_unpack("<HH",va(0x8d46860+208,392)))
    measure=lambda b:A["measure"](e,ph,b)
    pagebytes={}
    for ident,k in pairs:
        t=e[0x18f000+112*ident:0x18f000+112*(ident+1)].split(b"\0")[0]
        req(measure(t)>420,"unexpected short description")
        candidates=[]
        for i,c in enumerate(t):
            if c!=32:continue
            a,b=t[:i],t[i+1:]
            if not a or not b:continue
            x=a+b"  L+R SW 1/2";y=b+b"  L+R SW 2/2"
            if max(measure(x),measure(y))<=420:
                candidates.append(((0 if a.endswith(b".") and min(measure(a),measure(b))>=120 else 1,abs(measure(a)-measure(b))),a,b))
        req(bool(candidates),"cannot split")
        _,a,b=min(candidates)
        req(a+b" "+b==t,"text not preserved")
        pgs=[]
        for j,part in enumerate((a,b),1):
            suffix=f"L+R SW {j}/2".encode()
            pad=2
            while measure(part+b" "*(pad+1)+suffix)<=400:pad+=1
            pgs.append(part+b" "*pad+suffix+b"\0")
            req(measure(pgs[-1][:-1])<=400,"page width")
        pagebytes[ident]=pgs
    req(len(pagebytes)==98,"marker count")
    asm=(HERE/"a08k_shop_pages_core.s").read_text()
    for i in sorted(pagebytes):asm+=f" .word {i}, page_{i}_1, page_{i}_2\n"
    for i,pgs in sorted(pagebytes.items()):
        for j,b in enumerate(pgs,1):asm+=f"page_{i}_{j}:\n .byte "+",".join(str(x) for x in b)+"\n"
    return asm
def compile_blob(asm):
    with tempfile.TemporaryDirectory() as td:
        p=pathlib.Path(td);s=p/"shop.s";o=p/"shop.o";e=p/"shop.elf";b=p/"shop.bin"
        s.write_text(asm)
        for cmd in (["clang","--target=mipsel-none-elf","-march=mips2","-modd-spreg","-mno-abicalls","-fno-pic","-c",str(s),"-o",str(o)],
        ["ld.lld","-m","elf32ltsmip","-Ttext=0x8d46cc0","-e","shop_input",str(o),"-o",str(e)],
        ["llvm-objcopy","-O","binary","--only-section=.text",str(e),str(b)]):
            subprocess.run(cmd,check=True)
        blob=b.read_bytes();req(len(blob)==18360 and sha(blob)==BLOB,"compiled helper identity")
        return blob
def build(base,out):
    req(not out.exists() and sha(base.read_bytes())==BASE,"A08J input")
    seq=I["mapping"](base)
    e=literal(seq,OFF,3717568);req(sha(e)==ELF0,"EBOOT")
    phoff=struct.unpack_from("<I",e,28)[0];ph=[struct.unpack_from("<8I",e,phoff+32*i) for i in range(4)]
    req(ph[-1]==(1,3713152,148134912,0,4284,4284,5,16),"segment")
    blob=compile_blob(make_asm(e,ph))
    new=bytearray(e)
    for addr,old,dest in ((0x891830c,0x0e214b18,0x8d46cc0),(0x890f6e4,0x0e351a18,0x8d46e5c)):
        off=next(fo+addr-v for _,fo,v,_,sz,*_ in ph if v<=addr<v+sz)
        req(struct.unpack_from("<I",new,off)[0]==old,"hook preimage")
        struct.pack_into("<I",new,off,0x0c000000|(dest>>2&0x3ffffff))
    end=ph[-1][1]+ph[-1][4];pad=0x8d46cc0-(ph[-1][2]+ph[-1][4])
    headers=bytearray(e[phoff:phoff+128]);sz=ph[-1][4]+pad+len(blob)
    struct.pack_into("<III",headers,112,sz,sz,7)
    new=new[:end]+bytes(pad)+blob
    newph=(len(new)+15)&~15;new.extend(bytes(newph-len(new)));new.extend(headers);struct.pack_into("<I",new,28,newph)
    req(len(new)==3735936 and sha(new)==ELF1,"EBOOT output")
    req(literal(seq,OFF+len(e),SIZE-OFF-len(e))==bytes(SIZE-OFF-len(e)),"padding")
    req(literal(seq,49314,8)==both(len(e)) and literal(seq,32848,8)==both(SIZE//2048),"ISO9660")
    newseq=B["normalized"](B["writeops"](B["writeops"](B["writeops"](seq,OFF,[bytes(new)+bytes(NEWSIZE-OFF-len(new))]),49314,[both(len(new))]),32848,[both(NEWSIZE//2048)]))
    for lo,hi in ((0,32848),(32856,49314),(49322,OFF)):
        req(B["normalized"](B["sliceops"](seq,lo,hi-lo))==B["normalized"](B["sliceops"](newseq,lo,hi-lo)),"unrelated bytes")
    temp=out.with_name(out.name+".partial")
    try:
        with temp.open("xb") as f:
            f.write(b"\xd6\xc3\xc4\0\0")
            for w in B["windows"](newseq):f.write(B["window_bytes"](w))
        B["verify_mapping"](temp,854360064,NEWSIZE,newseq)
        req(sha(temp.read_bytes())==TARGET,"xdelta identity")
        temp.rename(out)
    except BaseException:
        temp.unlink(missing_ok=True);raise
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();build(a.base,a.output)
