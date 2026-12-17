#!/usr/bin/env python3
"""A08O: compact unreferenced ANM transformations, preserving resolved animation data.
This is a diagnostic candidate, not a proven transparency fix.
"""
import argparse, hashlib, io, pathlib, runpy, struct, subprocess
HERE=pathlib.Path(__file__).resolve().parent
B=runpy.run_path(str(HERE/"build_full_xdelta.py"))
R=runpy.run_path(str(HERE.parent/"RC13D_P20"/"rebuild.py"))
BASE="d0a68f8320b699829c0c8158aa55cbb41af576630022b53f8b6d082111155b3c"
TARGET="6b1a7817b68a3ebaeafcc6c3b4192b01f750207c5cf57a6c2566fc86bbb795dc"
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def pack(fmt,rows):return b"".join(struct.pack(fmt,*r) for r in rows)
def compact(b):
    req(sha(b)=="d505de479f4a1beca3de7dc3b4b1b9924451052b89afe4ca9ce7fc72397f6fe2","A08N block")
    h=list(struct.unpack_from("<10H",b));o=struct.unpack_from("<10I",b,20)
    req(h==(list((9001,7,123,1635,1,1,19,697,2,0))),"ANM counts")
    c=list(struct.iter_unpack("<6H",b[o[2]:o[3]]));t=list(struct.iter_unpack("<8h",b[o[6]:o[7]]))
    used=sorted({r[1] for r in c});idx={k:i for i,k in enumerate(used)}
    nc=[(r[0],idx[r[1]],*r[2:]) for r in c];nt=[t[i] for i in used]
    req(len(nt)==485,"transform inventory")
    req([(r[0],nt[r[1]],*r[2:]) for r in nc]==[(r[0],t[r[1]],*r[2:]) for r in c],"resolved animation changed")
    pp=[bytearray(b[o[i]:o[i+1]]) for i in range(8)]
    pp[2]=bytearray(pack("<6H",nc));pp[6]=bytearray(pack("<8h",nt))
    oo=[60]
    for p in pp:oo.append(oo[-1]+len(p))
    shift=oo[8]-o[8]
    for i in range(h[4]):
        j=8*i+4;struct.pack_into("<I",pp[3],j,struct.unpack_from("<I",pp[3],j)[0]+shift)
    for i in range(h[5]):
        j=12*i+8;v=struct.unpack_from("<I",pp[4],j)[0]
        if v:struct.pack_into("<I",pp[4],j,v+shift)
    h[7]=len(nt)
    out=struct.pack("<10H",*h)+struct.pack("<10I",*oo,o[9])+b"".join(pp)+b[o[8]:]
    req(len(out)==41676 and (len(out)+4)%16==0 and out[oo[8]-4:]==b[o[8]-4:],"palette/texture/alignment")
    req(sha(out)=="bd40e96f9621ef3228ef4cab42aeafeaace3fbf691629dfdf7a5247165e4896d","block output")
    return out
def read_mapping(p):
    out=[];v=B["readv"]
    with p.open("rb") as f:
        req(f.read(5)==b"\xd6\xc3\xc4\0\0","VCDIFF header")
        while flag:=f.read(1):
            req(flag in (b"\0",b"\1"),"window flag")
            sl,sp=(v(f),v(f)) if flag==b"\1" else (0,0)
            req(sp+sl<=854360064,"source bounds")
            n=v(f);raw=f.read(n);req(len(raw)==n,"window truncated")
            w=io.BytesIO(raw);tl=v(w);req(w.read(1)==b"\0","delta flags")
            dl,il,al=v(w),v(w),v(w);req(dl+il+al==n-w.tell(),"section lengths")
            d,i,a=[io.BytesIO(w.read(k)) for k in (dl,il,al)]
            count=0
            while op:=i.read(1):
                k=v(i);req(0<k<=tl-count,"op length")
                if op==b"\1":
                    x=d.read(k);req(len(x)==k,"literal");out.append(x)
                elif op==b"\x13":
                    x=v(a);req(x+k<=sl,"copy bounds");out.append((sp+x,k))
                else:raise ValueError("unsupported opcode")
                count+=k
            req(count==tl and not d.read(1) and not a.read(1),"window size")
    req(sum(map(B["plen"],out))==862797824,"ISO size")
    return B["normalized"](out)
def literal(seq,off,n):
    p=B["sliceops"](seq,off,n);req(all(isinstance(x,bytes) for x in p),"nonliteral")
    return b"".join(p)
def build(base,out,compressor):
    req(not out.exists() and sha(base.read_bytes())==BASE,"base/output")
    seq=read_mapping(base)
    s=literal(seq,511639552,4879155)
    req(sha(s)=="d44f0861373c9c9334cd3d1df8ad1aca3638137309c6e6460c5a6b38199ecfe7","START")
    raw=R["decode"](s);ms=R["inner"](raw);y=ms["anm0000.dat"]
    k,off,b=next((k,p,b) for k,p,b in R["blocks"](y) if k==68)
    nb=compact(b)
    yy=y[:off-4]+struct.pack("<I",len(nb)+4)+nb+y[off+len(b):]
    req([x[2] for x in R["blocks"](y) if x[0]!=68]==[x[2] for x in R["blocks"](yy) if x[0]!=68],"neighbor ANM")
    hs=16+32*len(ms);rr=bytearray(raw[:hs])
    for i,(name,member) in enumerate(ms.items()):
        rr.extend(yy if name=="anm0000.dat" else member)
        struct.pack_into("<I",rr,16+i*32,len(rr)-hs)
    body=subprocess.run([str(compressor.resolve()),str(s[12])],input=rr,capture_output=True,check=True).stdout
    ns=bytearray(s[:16])+body;struct.pack_into("<II",ns,4,len(rr),len(ns)-4)
    req(len(ns)==4878142 and sha(ns)=="bf5a5505ac0572411c656446dc786728e868b5c219ec308373945fa0ea87e8d6","START output")
    req(R["decode"](ns)==rr and all(R["inner"](rr)[k]==v for k,v in ms.items() if k!="anm0000.dat"),"START roundtrip")
    new=B["normalized"](B["writeops"](B["writeops"](seq,511639552,[bytes(ns)]),52920,[struct.pack("<I",len(ns))+struct.pack(">I",len(ns))]))
    for lo,hi in ((0,52920),(52928,511639552),(511639552+len(ns),862797824)):
        req(B["normalized"](B["sliceops"](seq,lo,hi-lo))==B["normalized"](B["sliceops"](new,lo,hi-lo)),"other ranges changed")
    temp=out.with_name(out.name+".partial")
    try:
        with temp.open("xb") as f:
            f.write(b"\xd6\xc3\xc4\0\0")
            for w in B["windows"](new):f.write(B["window_bytes"](w))
        req(read_mapping(temp)==new and sha(temp.read_bytes())==TARGET,"xdelta identity")
        temp.rename(out)
    except BaseException:
        temp.unlink(missing_ok=True);raise
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("base","output","compressor"):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();build(a.base,a.output,a.compressor)
