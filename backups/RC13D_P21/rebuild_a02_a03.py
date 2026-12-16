#!/usr/bin/env python3
"""P21 A02: compact ANM transform table without changing referenced values.
P21 A03: move titles exceeding the historical 19-byte runtime limit to the
existing long-string bank, preserving full text. Requires exact A01/A02 ISO.
Experimental, not visual QA approval. Never modifies input ISO.
"""
import argparse, pathlib, struct, subprocess, runpy, shutil
R=runpy.run_path(str(pathlib.Path(__file__).resolve().parent.parent/"RC13D_P20"/"rebuild.py"))
sha=R["sha"];file_sha=R["file_sha"];pack=R["pack"]
A01="4704c83effa75ccc59a41ff03b9ac8794c0ea38eb3cde0793e1990c8ae8e683b"
A02="b529f29986b318c14274bda9c7f25bc17eb1a337f32480dc2bf5fce29063a4b7"
A03="e70b608b42196194ae972081e707bca3c4950052af31eb2612f4f8865e531a5d"
OFF=511639552;EOFF=859052032;COFF=533397504
def read(p,o,n):
    with p.open("rb") as f:f.seek(o);v=f.read(n)
    assert len(v)==n
    return v
def sec(b,i,fmt):
    o=struct.unpack_from("<10I",b,20)
    return list(struct.iter_unpack(fmt,b[o[i]:o[i+1]]))
def compact(b):
    assert sha(b)=="de3755ddfcd43705af8252f681def2f4b126720ec47fdf1657a5db47e25b20c3"
    h=list(struct.unpack_from("<10H",b));o=list(struct.unpack_from("<10I",b,20))
    tr=sec(b,6,"<8h");co=sec(b,2,"<6H")
    unique=[];ids={};newco=[]
    for r in co:
        t=tr[r[1]]
        if t not in ids:ids[t]=len(unique);unique.append(t)
        newco.append((r[0],ids[t],*r[2:]))
    assert len(unique)==472
    assert all((a[0],tr[a[1]],*a[2:])==(z[0],unique[z[1]],*z[2:]) for a,z in zip(co,newco))
    shift=(len(unique)-len(tr))*16
    nb=bytearray(b[:o[6]]+pack("<8h",unique)+b[o[7]:])
    h[7]=len(unique);struct.pack_into("<10H",nb,0,*h)
    o[7]+=shift;o[8]+=shift;struct.pack_into("<10I",nb,20,*o)
    nb[o[2]:o[3]]=pack("<6H",newco)
    for i in range(h[4]):
        at=o[3]+8*i+4;struct.pack_into("<I",nb,at,struct.unpack_from("<I",b,at)[0]+shift)
    for i in range(h[5]):
        at=o[4]+12*i+8;old=struct.unpack_from("<I",b,at)[0]
        if old:struct.pack_into("<I",nb,at,old+shift)
    assert len(nb)==41404 and (len(nb)+4)%16==0
    assert nb[o[8]-4:]==b[o[8]-shift-4:]
    assert sec(nb,0,"<4H")==sec(b,0,"<4H") and sec(nb,1,"<6H")==sec(b,1,"<6H")
    assert sec(nb,5,"<8H")==sec(b,5,"<8H")
    assert sha(nb)=="6399dd8a7ac7f66a3e54567d741fa84d8176ea82c40b4fe759e89f3a368f3fad"
    return bytes(nb)
def replace_start(s,ns_map,compressor):
    raw=R["decode"](s);ms=R["inner"](raw);hs=16+32*len(ms);out=bytearray(raw[:hs])
    for i,(k,v) in enumerate(ms.items()):
        out.extend(ns_map.get(k,v));struct.pack_into("<I",out,16+32*i,len(out)-hs)
    body=subprocess.run([str(compressor.resolve()),str(s[12])],input=out,stdout=subprocess.PIPE,check=True).stdout
    packed=bytearray(s[:16])+body;struct.pack_into("<II",packed,4,len(out),len(packed)-4)
    assert R["decode"](packed)==out and R["inner"](out)=={k:ns_map.get(k,v) for k,v in ms.items()}
    assert len(packed)<=5013504
    return bytes(packed)
def rows(data,stride):
    n=struct.unpack_from("<I",data)[0];assert len(data)==8+n*stride
    for i in range(n):
        p=8+i*stride;raw=data[p+23:p+46];assert b"\0" in raw
        t=raw.split(b"\0",1)[0];assert not any(raw[len(t):])
        yield i,t
def title_fix(e0,inside,outside):
    assert sha(e0)=="9e7e89ae6950455d15adf2c45cf6b676cb7682ea8003d76b6c9b4792f88ba133"
    phoff=struct.unpack_from("<I",e0,28)[0]
    ph=[struct.unpack_from("<8I",e0,phoff+i*32) for i in range(4)]
    def va(addr,n):
        for _,fo,v,_,sz,*_ in ph:
            if v<=addr and addr+n<=v+sz:return e0[fo+addr-v:fo+addr-v+n]
        raise ValueError(hex(addr))
    def measure(b):
        gm=va(0x8d43840,0x200);wt=va(0x8912350,0x50)
        x=prev=i=0
        while i<len(b):
            c=b[i];i+=1
            if c<128:idx=glyph=c
            else:
                d=b[i];i+=1;assert c==0xf0 and 0x40<=d<0x5c
                idx=0x100+d;glyph=d+0x40
            g=gm[idx];q=wt[glyph//2];width=(q>>(4*(glyph&1)))&15
            z=va(0x8d43840+0x200+prev*32+g//4,1)[0]
            x+=width-((z>>(2*(g&3)))&3);prev=g
        return x
    before=list(rows(inside,246))+list(rows(outside,258));assert len(before)==896
    longs=sorted({t for _,t in before if len(t)>=20})
    assert len(longs)==26 and sum(len(t)>=20 for _,t in before)==64
    ids={t:1639+i for i,t in enumerate(longs)}
    base=0x18f000;seg=0x38a880;va0=0x8d45c00;no=seg+0x8d46300-va0
    oldwidths=[struct.unpack_from("<HH",e0,no+412+4*i) for i in range(36)]
    assert all(measure(e0[base+i*112:base+(i+1)*112].split(b"\0")[0])==v for i,v in oldwidths)
    e=bytearray(e0)
    for t,i in ids.items():
        pos=base+i*112;assert not any(e[pos:pos+112])
        e[pos:pos+112]=t.ljust(112,b"\0")
    assert struct.unpack_from("<I",e,0x18d97c)[0]==0x2d480667
    struct.pack_into("<I",e,0x18d97c,0x2d480681)
    phdata=bytearray(e[phoff:phoff+128]);size=ph[-1][4];end=seg+size;tabva=va0+size
    assert end==0x38b1ec and tabva==0x8d4656c
    assert struct.unpack_from("<3I",e,0x38b0e8)==(0x3c0808d4,0x2508649c,0x24090024)
    struct.pack_into("<3I",e,0x38b0e8,0x3c080000|((tabva+0x8000)>>16),0x25080000|(tabva&0xffff),0x24090000|62)
    table=pack("<HH",oldwidths+[(i,measure(t)) for t,i in ids.items()])
    struct.pack_into("<II",phdata,112,size+len(table),size+len(table))
    e=e[:end]+table;newph=(len(e)+15)&~15
    e.extend(bytes(newph-len(e)));e.extend(phdata);struct.pack_into("<I",e,28,newph)
    assert len(e)==3715952 and sha(e)=="17b253ae87c30c573464e6552abc00f7e3da12a30ed9f5aed1c10dca0447b7bc"
    def convert(data,stride):
        out=bytearray(data)
        for i,t in rows(data,stride):
            p=8+i*stride
            if len(t)>=20:
                out[p+23:p+46]=f"~@{ids[t]:04d}@~".encode().ljust(23,b"\0")
                j=ids[t];assert e[base+j*112:base+(j+1)*112].split(b"\0")[0]==t
            assert out[p:p+23]==data[p:p+23] and out[p+46:p+stride]==data[p+46:p+stride]
        return bytes(out)
    a,b=convert(inside,246),convert(outside,258)
    assert all(len(t)<=19 for _,t in list(rows(a,246))+list(rows(b,258)))
    assert sha(b)=="a6c0c7b517e0ddeee6adc45811b51139e873324766849348a065d8300622b1d4"
    return bytes(e),a,b
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["A02","A03"])
    for k in ("base","output","compressor"):p.add_argument(k,type=pathlib.Path)
    a=p.parse_args();assert not a.output.exists()
    assert file_sha(a.base)==(A01 if a.mode=="A02" else A02)
    n=struct.unpack("<I",read(a.base,52920,4))[0];s=read(a.base,OFF,n);ms=R["inner"](R["decode"](s))
    e=c=None
    if a.mode=="A02":
        y=ms["anm0000.dat"];k,o,b=next((k,o,b) for k,o,b in R["blocks"](y) if b[:2]==struct.pack("<H",9001))
        nb=compact(b);ny=y[:o-4]+struct.pack("<I",len(nb)+4)+nb+y[o+len(b):]
        assert all(x[2]==z[2] for x,z in zip(R["blocks"](y),R["blocks"](ny)) if x[0]!=k)
        ns=replace_start(s,{"anm0000.dat":ny},a.compressor)
        assert len(ns)==4957337 and sha(ns)=="678a92329caa1ef77f2354ae678a1560e8168df2c0f5e19f0829df5c3371b165"
        target=A02
    else:
        e,b,c=title_fix(read(a.base,EOFF,3715696),ms["char.dat"],read(a.base,COFF,102176))
        ns=replace_start(s,{"char.dat":b},a.compressor)
        assert len(ns)==4957072 and sha(ns)=="0a2678c6df77b1c37b7c27b61314b6b1200ce85e1bd1426a0a2717fcf65545be"
        target=A03
    tmp=a.output.with_name(a.output.name+".partial");assert not tmp.exists()
    try:
        shutil.copyfile(a.base,tmp)
        with tmp.open("r+b") as f:
            f.seek(OFF);f.write(ns);f.seek(52920);f.write(struct.pack("<I",len(ns))+struct.pack(">I",len(ns)))
            if e is not None:
                f.seek(COFF);f.write(c);f.seek(EOFF);f.write(e);f.seek(49314);f.write(struct.pack("<I",len(e))+struct.pack(">I",len(e)))
        assert file_sha(tmp)==target
        tmp.rename(a.output)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    print(target)
if __name__=="__main__":main()
