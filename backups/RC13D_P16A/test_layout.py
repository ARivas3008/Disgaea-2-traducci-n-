#!/usr/bin/env python3
"""MIPS helper geometry regression checks. Native calls are stubs."""
import pathlib, re, struct, tempfile
from rebuild import compile_helper
VA=0x08d45c00
MASK=0xffffffff
def signed(x):return x if x<0x80000000 else x-0x100000000
def simulate(id,suf,state,flag1,flag2,blob,measured_direct=100,custom=None):
    ptr=0x09000000;stack=0x09ff0000;ret=0x09001000
    suffix=b' ha sido aprobada, pero\x81\x40'
    token=b'\xf0V~@'+id.encode()+b'@~\xf0W'
    raw=(token+(suffix if suf else b'')) if custom is None else custom
    mem={VA+i:v for i,v in enumerate(blob)}
    mem.update({ptr+i:v for i,v in enumerate(raw+b'\0'+bytes(16))})
    mem[0x08d32bac]=flag1;mem[0x08bb78b5]=flag2
    reg=[0]*32;reg[4:7]=[ptr,*state];reg[29]=stack;reg[31]=ret
    reg[16:24]=list(range(100,108));saved=reg[16:24].copy()
    calls=[];pc=VA;pending=None
    def load(addr,n):return sum(mem[addr+i]<<(8*i) for i in range(n))
    def store(addr,v,n):
        for i in range(n):mem[addr+i]=(v>>(8*i))&255
    def cstr(addr):
        arr=[]
        while mem[addr]:arr.append(mem[addr]);addr+=1
        return bytes(arr)
    for k in range(5000):
        if pc==ret:break
        if pc in (0x089215f0,0x088a734c,0x088a84e0):
            if pc==0x089215f0:
                assert cstr(reg[4])==raw;calls.append(('measure',raw))
            elif pc==0x088a734c:calls.append(('frame',*reg[4:10]))
            else:calls.append(('draw',reg[4],reg[5],cstr(reg[8])))
            for j in [2,3,*range(4,16),24,25]:reg[j]=0xdead0000+j
            if pc==0x089215f0:reg[2]=measured_direct
            pc=reg[31];continue
        word=load(pc,4);op=word>>26;rs=word>>21&31;rt=word>>16&31;rd=word>>11&31;sh=word>>6&31;fn=word&63;imm=word&65535;si=imm if imm<32768 else imm-65536
        x,y=reg[rs],reg[rt];nxt=None
        if op==0:
            if fn==0:reg[rd]=y<<sh
            elif fn==3:reg[rd]=signed(y)>>sh
            elif fn==8:nxt=x
            elif fn==0x25:reg[rd]=x|y
            elif fn==0x23:reg[rd]=x-y
            elif fn==0x2a:reg[rd]=int(signed(x)<signed(y))
            else:raise ValueError(hex(word))
        elif op in (2,3):
            nxt=((pc+4)&0xf0000000)|((word&0x3ffffff)<<2)
            if op==3:reg[31]=pc+8
        elif op in (4,5):nxt=pc+4+4*si if ((x==y)==(op==4)) else pc+8
        elif op==9:reg[rt]=x+si
        elif op==11:reg[rt]=int(x<(si&MASK))
        elif op==13:reg[rt]=x|imm
        elif op==15:reg[rt]=imm<<16
        elif op==17:pass # mtc1: no floating-point rendering is simulated
        elif op in (0x20,0x24,0x25,0x23):
            v=load((x+si)&MASK,{0x20:1,0x24:1,0x25:2,0x23:4}[op])
            if op==0x20 and v>=128:v-=256
            reg[rt]=v
        elif op==0x2b:store((x+si)&MASK,y,4)
        else:raise ValueError(hex(word))
        reg=[v&MASK for v in reg];reg[0]=0
        if pending is not None:
            assert nxt is None;pc=pending;pending=None
        else:pc+=4;pending=nxt
    else:raise ValueError("loop")
    assert reg[16:24]==saved and reg[29]==stack
    return calls,reg[2],reg[3],token,suffix

def main():
    source=pathlib.Path(__file__).with_name("layout.s")
    with tempfile.TemporaryDirectory() as tmp:
        blob=compile_helper(source,pathlib.Path(tmp))
    rows=[(struct.pack('<I',int(a,16)).decode(),int(b),int(c)) for a,b,c in re.findall(r'\.word 0x([0-9a-f]+)\s+\.2byte (\d+),(\d+)',source.read_text())]
    assert len(rows)==87
    tests=maxw=three=two=0
    for id,plain,sufw in rows:
        for suf in (0,1):
            for first in (0,1):
                for second in (0,1):
                    for f1 in (0,1):
                        for f2 in (0,1):
                            calls,width,y,token,suffix=simulate(id,suf,(first,second),f1,f2,blob)
                            draw=[x for x in calls if x[0]=='draw'];frame=[x for x in calls if x[0]=='frame'][0]
                            long=id in ('1619','1621');split=suf and sufw+16>480
                            num=1+long+bool(split)
                            assert len(draw)==num,(id,suf,draw,num)
                            expectw=(267 if id=='1619' else 291) if long else (plain if split or not suf else sufw)
                            assert width==max(expectw+16,306 if first and second and not f1 and not f2 else 196)
                            assert frame[1]==(480-width)//2 and frame[2]==58 and frame[4]==width and frame[5]==40+17*(num-1)
                            assert y==58+17*(num-1) and [d[2] for d in draw]==[63+i*17 for i in range(num)]
                            assert all(d[1]==frame[1]+8 for d in draw) and frame[1]>=0
                            if split:assert draw[-1][3]==suffix[1:]
                            if not long:assert draw[0][3]==(token if split or not suf else token+suffix)
                            tests+=1;maxw=max(width,maxw);three+=num==3;two+=num==2
    assert (tests,maxw,three,two)==(2784,480,32,128)
    print({"pass":tests,"max_frame_width":maxw,"three_title_rows":three,"two_title_rows":two,"native_render":False})

if __name__=="__main__":main()
