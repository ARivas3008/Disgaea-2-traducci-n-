"""Native RC12U atlas and MIPS helpers used by the RC12V diagnostic.
Based on diagnostico/spacing.py in the exact RC12U cumulative backup.
"""
import struct, string
ASCII=string.ascii_letters+string.digits+"!?,.:;-/()[]{}'\""
ACCENT="áéíóúÁÉÍÓÚñÑüÜäàìùāō¡¿«»º—·–"
def alias(c):
    t=0x5c+string.printable.index(c);return 0x2360+t+(t>=0x7f)
def get16(b,i):return struct.unpack_from("<H",b,2*i)[0]
def pixel_addr(g,x,y):
    page,cell=divmod(g,1296);row,col=divmod(cell,36);x+=14*col;y+=14*row
    bx=x//2;return page,1040+((y//8)*16+bx//16)*128+(y%8)*16+bx%16,4*(x&1)
def tile(pages,g):
    out=[]
    for y in range(14):
        for x in range(14):
            page,off,sh=pixel_addr(g,x,y);out.append((pages[page][off]>>sh)&15)
    return bytes(out)
def extent(ink):
    xs=[i%14 for i,b in enumerate(ink) if b]
    return (min(xs),max(xs)) if xs else None
def elfoff(e,va,n=4):
    ph=struct.unpack_from("<I",e,28)[0];sz,cnt=struct.unpack_from("<HH",e,42)
    for i in range(cnt):
        t,off,v,pa,fs,ms,fl,al=struct.unpack_from("<8I",e,ph+i*sz)
        if t==1 and v<=va and va+n<=v+fs:return off+va-v
    raise ValueError(hex(va))
R={n:i for i,n in enumerate("zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra".split())}
def I(op,rt,rs,imm):return op<<26|R[rs]<<21|R[rt]<<16|(imm&65535)
def A(fn,rd,rs="zero",rt="zero"):return R[rs]<<21|R[rt]<<16|R[rd]<<11|fn
def shift(rd,rt,n,fn=0):return R[rt]<<16|R[rd]<<11|n<<6|fn
def J(va):return 0x08000000|((va>>2)&0x3ffffff)
def words(*w):return struct.pack("<"+"I"*len(w),*w)
