#!/usr/bin/env python3
"""A08I diagnostic control: restore only the authentic original ANM archive.
The output is a cumulative ISO VCDIFF, NOT a Spanish banner fix or approved release.
"""
import argparse, hashlib, io, pathlib, runpy, struct, subprocess
HERE=pathlib.Path(__file__).resolve().parent
B=runpy.run_path(str(HERE/"build_full_xdelta.py"))
R=runpy.run_path(str(HERE.parent/"RC13D_P20"/"rebuild.py"))
BASE="e46fdee6b25191749e921503f4e1916ef5610d2618bda454cb3969d79f550710"
TARGET="768da0b6049fbb81a7b1266db402c5c8c5dad332796f3bb00e5e73a5aca5f243"
JP_START="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"
OLD_START="47537b6522071381fbf9096028d600617e69d904234451a5988afd39ffc1cdb8"
NEW_START="ad1a82f05ed362a9da750f05bbd216b7195a6d76b58852d4b6bfc22143b3121d"
ANM="fab554856f168604b0e3cb587cec479b554ffd339052b267d31b651eff360d85"
SIZE=862771200
OFF=511639552
FIELD=52920
def req(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def mapping(p):
    seq=[];v=B["readv"]
    with p.open("rb") as f:
        req(f.read(5)==b"\xd6\xc3\xc4\0\0","VCDIFF header")
        while flag:=f.read(1):
            req(flag in (b"\0",b"\1"),"flag")
            sl,sp=(v(f),v(f)) if flag==b"\1" else (0,0)
            req(sp+sl<=854360064,"source bounds")
            n=v(f);raw=f.read(n);req(len(raw)==n,"window truncated")
            w=io.BytesIO(raw);tl=v(w);req(w.read(1)==b"\0","compression")
            dl,il,al=(v(w),v(w),v(w))
            req(dl+il+al==n-w.tell(),"section sizes")
            d,i,a=[io.BytesIO(w.read(k)) for k in (dl,il,al)]
            count=0
            while op:=i.read(1):
                k=v(i);req(0<k<=tl-count,"opcode length")
                if op==b"\1":
                    x=d.read(k);req(len(x)==k,"literal");seq.append(x)
                elif op==b"\x13":
                    x=v(a);req(x+k<=sl,"copy bounds");seq.append((sp+x,k))
                else:raise ValueError("opcode")
                count+=k
            req(count==tl and not d.read(1) and not a.read(1),"window lengths")
    seq=B["normalized"](seq);req(sum(map(B["plen"],seq))==SIZE,"target size")
    return seq
def literal(seq,off,n):
    p=B["sliceops"](seq,off,n)
    req(all(isinstance(q,bytes) for q in p),"range not literal")
    return b"".join(p)
def build(jp,base,out,compressor):
    req(not out.exists() and sha(base.read_bytes())==BASE,"base/output")
    j=jp.read_bytes();req(len(j)==5012594 and sha(j)==JP_START,"original START")
    native=R["inner"](R["decode"](j))["anm0000.dat"];req(sha(native)==ANM,"native ANM")
    seq=mapping(base);s=literal(seq,OFF,4875724);req(sha(s)==OLD_START,"translated START")
    raw=R["decode"](s);ms=R["inner"](raw);old=ms["anm0000.dat"]
    before=list(R["blocks"](old));after=list(R["blocks"](native))
    req(len(before)==len(after)==73 and [x[0] for x,y in zip(before,after) if x[2]!=y[2]]==[68],"ANM isolation")
    hs=16+32*len(ms);newraw=bytearray(raw[:hs])
    for i,(k,b) in enumerate(ms.items()):
        newraw.extend(native if k=="anm0000.dat" else b)
        struct.pack_into("<I",newraw,16+32*i,len(newraw)-hs)
    body=subprocess.run([str(compressor.resolve()),str(s[12])],input=newraw,capture_output=True,check=True).stdout
    ns=bytearray(s[:16])+body;struct.pack_into("<II",ns,4,len(newraw),len(ns)-4)
    req(len(ns)==4875416 and sha(ns)==NEW_START and R["decode"](ns)==newraw,"START output")
    nm=R["inner"](newraw)
    req(nm["anm0000.dat"]==native and all(v==nm[k] for k,v in ms.items() if k!="anm0000.dat"),"START neighbors")
    new=B["normalized"](B["writeops"](B["writeops"](seq,OFF,[bytes(ns)]),FIELD,[struct.pack("<I",len(ns))+struct.pack(">I",len(ns))]))
    for lo,hi in ((0,FIELD),(FIELD+8,OFF),(OFF+max(len(s),len(ns)),SIZE)):
        req(B["normalized"](B["sliceops"](seq,lo,hi-lo))==B["normalized"](B["sliceops"](new,lo,hi-lo)),"unrelated mapping")
    temp=out.with_name(out.name+".partial")
    try:
        with temp.open("xb") as f:
            f.write(b"\xd6\xc3\xc4\0\0")
            for w in B["windows"](new):f.write(B["window_bytes"](w))
        req(mapping(temp)==new and sha(temp.read_bytes())==TARGET,"patch output")
        temp.rename(out)
    except BaseException:
        temp.unlink(missing_ok=True);raise
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("jp_start","base_a08h","out","compressor"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args();build(a.jp_start,a.base_a08h,a.out,a.compressor)
