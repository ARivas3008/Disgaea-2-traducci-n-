#!/usr/bin/env python3
"""RC12V: conservative contour-based pair adjustment, exact RC12U input.
Developer diagnostic. Only the persistent generic FontB renderer is targeted.
"""
import hashlib, struct, pathlib, json, string, sys
from spacing import tile, get16, alias, ASCII, ACCENT, extent, I, A, shift, J, words, elfoff
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
ELF="d37256e5fbebcb77f07d38309f4c9e21e08249ad774fa4fc4b178c9a0a33d0c4"
START="5efdb602d1ef636de24252b6f4f5762321e0fedc577677cace602facc2f44def"
def decode(b):
    need(sha(b)==START,"START RC12U pin")
    n=struct.unpack_from("<I",b,4)[0];m=b[12];o=bytearray();i=16
    while i<len(b):
        c=b[i];i+=1
        if c!=m:o.append(c);continue
        d=b[i];i+=1
        if d==m:o.append(m);continue
        l=b[i];i+=1;d-=d>m
        need(0<l<=d<=len(o),"native LZS")
        o.extend(o[len(o)-d:len(o)-d+l])
    need(len(o)==n,"decoded length");return bytes(o)
def members(raw):
    n=struct.unpack_from("<I",raw)[0];base=16+32*n;p=base;out={}
    for i in range(n):
        at=16+32*i;e=base+struct.unpack_from("<I",raw,at)[0]
        name=raw[at+4:at+32].split(b"\0")[0].decode()
        need(p<=e<=len(raw) and name not in out,"directory")
        out[name]=raw[p:e];p=e
    need(p==len(raw),"directory end");return out
def profile(g,th):
    out=[]
    for y in range(14):
        xs=[x for x in range(14) if g[y*14+x]>=th]
        out.append((min(xs),max(xs)) if xs else None)
    return out
def adjustment(a,b,ap,bp,ac,bc,base):
    # 1 px baseline. Permit isolated weak fringe adjacency, never ink overlap.
    for k in (2,1):
        d=base-k
        if d<2:continue
        g=[(y,d+bp[y][0]-ap[y][1]-1) for y in range(14) if ap[y] and bp[y]]
        if not g or any(v<0 for y,v in g):continue
        z=[y for y,v in g if v==0]
        if len(z)>1 or any(a[y*14+ap[y][1]]>=8 and b[y*14+bp[y][0]]>=8 for y in z):continue
        if any(d+bc[yy][0]-ac[y][1]<2 for y in range(14) if ac[y] for yy in range(max(0,y-1),min(14,y+2)) if bc[yy]):continue
        return k
    return 0
def calculate(start):
    a=members(decode(start));pages=[a[n] for n in ("FontB0000.txp","FontB0001.txp")]
    chars=[c for c in ASCII+ACCENT if c.isalpha()]
    need(len(chars)==73 and len(set(chars))==73,"alphabet scope")
    glyphs={};bases={};profiles={};mapping=bytearray(512)
    for j,c in enumerate(chars,1):
        ix=alias(c) if ord(c)<128 else 0x23a0+ACCENT.index(c)
        g=tile(pages,get16(a["fontB.fnt"],ix));ex=extent(g)
        base=15-(get16(a["fontB.ftd"],ix)>>8)
        need(ex and ex==(0,base-2),"RC12U geometry "+c)
        if ord(c)<128:
            i=ord(c)-31;need(get16(a["fontB.fnt"],i)==get16(a["fontB.fnt"],ix) and get16(a["fontB.ftd"],i)==get16(a["fontB.ftd"],ix),"ASCII alias consistency")
            mapping[ord(c)]=j
        mapping[256+ix-0x2360]=j
        glyphs[c]=g;bases[c]=base;profiles[c]=(profile(g,1),profile(g,8))
    packed=bytearray((len(chars)+1)*32);pairs={};counts=[0,0,0]
    for i,c in enumerate(chars,1):
        for j,d in enumerate(chars,1):
            k=adjustment(glyphs[c],glyphs[d],profiles[c][0],profiles[d][0],profiles[c][1],profiles[d][1],bases[c])
            packed[i*32+j//4]|=k<<(2*(j%4));counts[k]+=1
            if k:pairs[c+d]=-k
    return bytes(mapping),bytes(packed),dict(chars="".join(chars),counts=counts,adjustments=pairs,baseline=bases,source_start=START,mask_threshold=8)
def patch_elf(elf,mapping,table):
    need(sha(elf)==ELF,"RC12U ELF pin")
    a=bytearray(elf);ph=struct.unpack_from("<I",elf,28)[0]
    need(struct.unpack_from("<HH",elf,42)==(32,3),"program header")
    seg=ph+64
    t,off,va,pa,fs,ms,fl,al=struct.unpack_from("<8I",elf,seg)
    need((t,off,va,pa,fs,ms,fl,al)==(1,0x18a4d0,0x08d41000,0,0x2730,0x2730,7,16),"last segment")
    caveoff=off+fs;cave=va+fs
    w=[];branches=[];labels={}
    def emit(*v):w.extend(v)
    def label(n):labels[n]=len(w)
    def br(op,rs,rt,d,delay=0):branches.append((len(w),op,rs,rt,d));emit(0,delay)
    emit(I(15,"t0","zero",0x08c5),I(35,"t0","t0",0x5bc8))
    br(4,"t0","zero","return")
    emit(I(37,"t1","t0",2),I(9,"t0","zero",0xc00))
    br(5,"t0","t1","return")
    emit(I(11,"t0","v1",3))
    br(5,"t0","zero","return")
    mapsite=len(w);emit(0,0)
    emit(I(9,"t0","zero",0xf0))
    br(4,"s2","t0","cur_private")
    emit(I(11,"t0","s2",128))
    br(4,"t0","zero","return")
    emit(A(33,"t1","t4","s2"))
    br(4,"zero","zero","cur_get")
    label("cur_private")
    emit(I(12,"t1","s1",0xff),I(9,"t1","t1",256),A(33,"t1","t4","t1"))
    label("cur_get")
    emit(I(36,"t1","t1",0))
    br(4,"t1","zero","return")
    emit(I(36,"t2","fp",0),I(9,"t0","zero",0xf0))
    br(4,"t2","t0","next_private")
    emit(I(11,"t0","t2",128))
    br(4,"t0","zero","return")
    emit(I(9,"t0","zero",76))
    br(4,"t2","t0","check_control")
    emit(I(9,"t0","zero",82))
    br(5,"t2","t0","next_ascii")
    label("check_control")
    emit(I(36,"t0","fp",1),I(9,"t0","t0",-48),I(11,"t0","t0",10))
    br(5,"t0","zero","return")
    label("next_ascii")
    emit(A(33,"t2","t4","t2"))
    br(4,"zero","zero","next_get")
    label("next_private")
    emit(I(36,"t2","fp",1),I(9,"t2","t2",256),A(33,"t2","t4","t2"))
    label("next_get")
    emit(I(36,"t2","t2",0))
    br(4,"t2","zero","return")
    emit(shift("t1","t1",5),shift("t0","t2",2,2),A(33,"t1","t1","t0"),
         I(9,"t4","t4",512),A(33,"t4","t4","t1"),I(36,"t0","t4",0),
         I(12,"t3","t2",3),shift("t3","t3",1),A(6,"t0","t3","t0"),I(12,"t0","t0",3),
         A(35,"s5","s5","t0"))
    label("return")
    emit(J(0x088a9d24),0)
    for i,op,rs,rt,d in branches:w[i]=I(op,rt,rs,labels[d]-i-1)
    mapva=cave+4*len(w)
    w[mapsite]=I(15,"t4","zero",mapva>>16)
    w[mapsite+1]=I(13,"t4","t4",mapva&65535)
    payload=words(*w)+mapping+table
    need(len(mapping)==512 and len(table)==74*32,"table shape")
    need(caveoff+len(payload)<0x1c0000 and not any(elf[caveoff:caveoff+len(payload)]),"free segment extent")
    a[caveoff:caveoff+len(payload)]=payload
    newsize=fs+len(payload);struct.pack_into("<II",a,seg+16,newsize,newsize)
    site=elfoff(elf,0x08d43700)
    need(elf[site:site+8]==words(J(0x088a9d24),A(33,"s5","s5","v1")),"old advance jump")
    a[site:site+4]=words(J(cave))
    need(len(a)==len(elf) and a[0x1c0000:]==elf[0x1c0000:],"row bank")
    return bytes(a),dict(site=hex(0x08d43700),cave=hex(cave),code_bytes=4*len(w),map_va=hex(mapva),payload_bytes=len(payload),elf_sha256=sha(a))
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("start",type=pathlib.Path);p.add_argument("elf",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);p.add_argument("report",type=pathlib.Path)
    x=p.parse_args();need(not x.out.exists() and not x.report.exists(),"new outputs")
    m,t,r=calculate(x.start.read_bytes());e,q=patch_elf(x.elf.read_bytes(),m,t)
    x.out.write_bytes(e);x.report.write_text(json.dumps({**r,**q},ensure_ascii=False,indent=2)+"\n")
