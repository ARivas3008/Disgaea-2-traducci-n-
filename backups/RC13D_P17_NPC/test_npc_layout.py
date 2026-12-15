#!/usr/bin/env python3
"""Audit exact P16A NPC inventory and test compiled P17 helper (native calls stubbed)."""
import pathlib,struct,re,tempfile,argparse
from rebuild import BASE,fsha,compile_helper,NPC_VA
npcva=NPC_VA

def iso_files(f):
    f.seek(16*2048+156);r=f.read(34)
    pending=[("",int.from_bytes(r[2:6],"little"),int.from_bytes(r[10:14],"little"))];out={}
    while pending:
        path,lba,size=pending.pop()
        f.seek(lba*2048);data=f.read(size);i=0
        while i<len(data):
            n=data[i]
            if not n:i=(i//2048+1)*2048;continue
            r=data[i:i+n];i+=n;name=r[33:33+r[32]].decode("ascii")
            if name in ("\x00","\x01"):continue
            l,z=struct.unpack_from("<I",r,2)[0],struct.unpack_from("<I",r,10)[0]
            if r[25]&2:pending.append((path+"/"+name,l,z))
            else:out[path+"/"+name]=(l,z)
    return out

def decode(s):
    size,packed=struct.unpack_from("<II",s,4);marker=s[12];assert packed==len(s)-4
    out=bytearray();i=16
    while i<len(s):
        b=s[i];i+=1
        if b!=marker:out.append(b);continue
        d=s[i];i+=1
        if d==marker:out.append(marker);continue
        n=s[i];i+=1
        if d>marker:d-=1
        assert 0<d<=len(out) and n>0
        out.extend((out[-d:]*((n+d-1)//d))[:n])
    assert len(out)==size
    return bytes(out)

def start_char(data):
    raw=decode(data);n=struct.unpack_from("<I",raw)[0];base=16+32*n;p=base
    for i in range(n):
        t=16+32*i;end=base+struct.unpack_from("<I",raw,t)[0]
        if raw[t+4:t+32].split(b"\0")[0]==b"char.dat":return raw[p:end]
        p=end
    raise ValueError("char.dat missing")

def title_rows(data,stride,kind):
    n=struct.unpack_from("<I",data)[0];assert len(data)==8+n*stride
    for i in range(n):
        r=data[8+i*stride:8+(i+1)*stride]
        name=r[:23].split(b"\0")[0];title=r[23:46].split(b"\0")[0]
        yield kind,i,name,title,expand(title),r[46]

def va(a,n):
    phoff=struct.unpack_from("<I",elf,28)[0];phnum=struct.unpack_from("<H",elf,44)[0]
    for i in range(phnum):
        typ,o,v,pa,sz,mem,fl,al=struct.unpack_from("<8I",elf,phoff+i*32)
        if v<=a and a+n<=v+sz:return elf[o+a-v:o+a-v+n]
    raise ValueError(hex(a))

def expand(b):
    def lookup(m):
        i=int(m.group(1));slot=elf[0x18f000+i*112:0x18f000+(i+1)*112]
        assert len(slot)==112 and b"\0" in slot
        return slot.split(b"\0")[0]
    return re.sub(rb"~@([0-9]{4})@~",lookup,b)

def oldmeasure(b):
    i=w=0
    while i<len(b):
        c=b[i];i+=1
        if c==32:w+=7
        elif c<128:w+=15
        else:
            d=b[i] if i<len(b) else 0;i+=1
            w+=14 if c==0x81 and d in [0x7e,0x9b,0xa0,0xa2] else 15
    return w

def prop_measure(b):
    groupmap=va(0x8d43840,0x200);widthtab=va(0x8912350,0x50)
    x=prev=i=0
    while i<len(b):
        c=b[i];i+=1
        if c==0:break
        if c==0x7e:return oldmeasure(b)
        if c<128:idx=glyph=c
        else:
            assert i<len(b);d=b[i];i+=1
            if c==0xf0 and 0x40<=d<0x5c:idx=0x100+d;glyph=d+0x40
            else:
                x+=15;prev=0
                if c==0x82 and 0x4f<=d<=0x58:x-=2+(3 if d==0x50 else 0)
                if c==0x81 and d==0x40:x-=13
                if c==0x81 and d==0x93:x-=1
                continue
        g=groupmap[idx];q=widthtab[glyph//2];w=(q>>(4*(glyph&1)))&15
        z=va(0x8d43840+0x200+prev*32+g//4,1)[0]
        x+=w-((z>>(2*(g&3)))&3);prev=g
    return x

def sim_npc(mode,name,title,fallback=prop_measure,startptr=0x09000001):
    mask=0xffffffff;ret=0x09001000;sp=0x09ff0000;np=0x09010004;ptr=startptr
    mem={npcva+i:v for i,v in enumerate(npcblob)}
    mem.update({ptr+i:v for i,v in enumerate(title+b"\0")})
    mem.update({np+i:v for i,v in enumerate(name+b"\0")})
    reg=[0]*32;reg[16:24]=list(range(100,108));reg[17]=np-4;reg[29]=sp;reg[31]=ret
    reg[4:11]=[321-oldmeasure(title) if mode==0 else 314,17 if mode==0 else 25,0xc7a7,0x8973fa4 if mode==0 else 0x8973ee4,ptr,8,0]
    fp=[0]*32;fp[12]=fp[13]=0x3f800000
    saved=reg[16:24].copy();args=reg[6:11].copy();pc=npcva+8*mode;pending=None;calls=[];output=None
    def load(a,n):return sum(mem[a+i]<<(i*8) for i in range(n))
    def store(a,v,n):
        for i in range(n):mem[a+i]=v>>(8*i)&255
    def cstr(a):
        out=[]
        while mem[a]:out.append(mem[a]);a+=1
        return bytes(out)
    for k in range(5000):
        if pc==ret:break
        if pc==0x089215f0:
            raw=cstr(reg[4]);calls.append(raw)
            for j in [2,3,*range(4,16),24,25]:reg[j]=0xdead0000+j
            fp[12]=fp[13]=0xdeadbeef;reg[2]=fallback(raw);pc=reg[31];continue
        if pc==0x088a84e0:
            assert reg[6:11]==args and fp[12]==fp[13]==0x3f800000
            assert reg[16:24]==saved and reg[29]==sp and reg[31]==ret
            output=(reg[4],reg[5],cstr(reg[8]));pc=reg[31];continue
        word=load(pc,4);op=word>>26;rs=word>>21&31;rt=word>>16&31;rd=word>>11&31;sh=word>>6&31;fn=word&63;imm=word&65535;si=imm if imm<32768 else imm-65536
        x,y=reg[rs],reg[rt];nxt=None
        if op==0:
            if fn==0:reg[rd]=y<<sh
            elif fn==8:nxt=x
            elif fn==0x25:reg[rd]=x|y
            elif fn==0x21:reg[rd]=x+y
            elif fn==0x23:reg[rd]=x-y
            elif fn==0x2b:reg[rd]=int(x<y)
            else:raise ValueError(hex(word))
        elif op in (2,3):
            nxt=((pc+4)&0xf0000000)|((word&0x3ffffff)<<2)
            if op==3:reg[31]=pc+8
        elif op in (4,5):nxt=pc+4+4*si if ((x==y)==(op==4)) else pc+8
        elif op==9:reg[rt]=x+si
        elif op==10:reg[rt]=int((x if x<0x80000000 else x-0x100000000)<si)
        elif op==11:reg[rt]=int(x<(si&mask))
        elif op==13:reg[rt]=x|imm
        elif op==15:reg[rt]=imm<<16
        elif op in (0x24,0x25,0x23):reg[rt]=load((x+si)&mask,{0x24:1,0x25:2,0x23:4}[op])
        elif op==0x2b:store((x+si)&mask,y,4)
        elif op==0x39:store((x+si)&mask,fp[rt],4)
        elif op==0x31:fp[rt]=load((x+si)&mask,4)
        else:raise ValueError(hex(word))
        reg=[v&mask for v in reg];reg[0]=0
        if pending is not None:
            assert nxt is None;pc=pending;pending=None
        else:pc+=4;pending=nxt
    else:raise ValueError("loop")
    assert output is not None
    return output,calls

def main(path):
    global elf,npcblob
    assert fsha(path)==BASE
    with path.open("rb") as f:
        files=iso_files(f)
        def read(name):
            l,n=files[name];f.seek(l*2048);return f.read(n)
        elf=read("/PSP_GAME/SYSDIR/EBOOT.BIN")
        rows=list(title_rows(start_char(read("/PSP_GAME/USRDIR/START_JP.LZS")),246,"START"))+list(title_rows(read("/PSP_GAME/USRDIR/CHAR.DAT"),258,"CHAR"))
    assert len(rows)==896
    titles={int(r[3][2:6]):prop_measure(r[4]) for r in rows if r[3].startswith(b"~@")}
    assert len(titles)==36 and sum(r[3].startswith(b"~@") for r in rows)==84
    source=pathlib.Path(__file__).with_name("npc_layout.s")
    with tempfile.TemporaryDirectory() as td:npcblob=compile_helper(source,pathlib.Path(td))
    count=rowmoves=leftmoves=maxright=0
    for kind,idx,name,raw,text,sex in rows:
        w=prop_measure(text);n=prop_measure(expand(name))
        if name.startswith(b"~@") and int(name[2:6]) not in titles:n=prop_measure(name)
        for mode in (0,1):
            got,calls=sim_npc(mode,name,raw)
            expected=(27,68) if mode==0 and 321-w<n+35 else ((321-w,17) if mode==0 else (min(314,464-w),25))
            assert got==(*expected,raw),(kind,idx,mode,got,expected)
            assert got[0]+w<=(329 if mode==0 else 464)
            rowmoves+=mode==0 and got[1]==68;leftmoves+=mode==1 and got[0]<314
            maxright=max(maxright,got[0]+w);count+=1
    assert (count,rowmoves,leftmoves,maxright)==(1792,7,51,464)
    extra=0
    for raw in [b"",b"~",b"~@",b"~@0",b"~@0013",b"~@0013@",b"~@0013@~tail",b"~@9999@~",b"~@0x13@~"]:
        for mode in (0,1):
            got,cc=sim_npc(mode,b"Adell",raw);assert got[2]==raw and raw in cc;extra+=1
    for title in [b"~@0013@~",b"~@0030@~",b"~@0001@~",b"Guia"]:
        for name in [b"A",b"WWWWWWWWWWWWWWWWWWWWWW",b""]:
            for mode in (0,1):
                got,cc=sim_npc(mode,name,title);assert got[2]==title;extra+=1
    assert extra==42
    print({"pass_inventory":count,"pass_extra":extra,"separate_row":rowmoves,"right_shift":leftmoves,"max_right":maxright,"native_render":False})

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("p16a_iso",type=pathlib.Path);main(ap.parse_args().p16a_iso)
