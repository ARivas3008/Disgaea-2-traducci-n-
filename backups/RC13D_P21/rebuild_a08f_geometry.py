#!/usr/bin/env python3
"""A08F experimental geometry patch; input exact A07 EBOOT, not a standalone patcher."""
import hashlib, struct, pathlib, argparse
BEFORE="287916808d721df57d0d49df58470a16c421cd7e43e34fd48d39fdcbc07e96ad"
AFTER="261943f789c65b592cd27d7ca667011683f3e3f2970ef5161ded749b9158b835"
# Relocatable local branches; external JAL/J targets fixed. Linked entry
# aligned by lld to 0x08d46ac0, installed at 0x08d46ab8 (no absolute local jumps).
BLOB=bytes.fromhex("a048240e0000000025400002000009910900201101000825d0ff29250a002a2dfaff4011ffff2925f8ff205507004224f6ff00100a004224b119350a00000000")
PATCHES=[
(0x8924b04,0x240401bc,0x240401c2),
(0x8924b90,0x240d0008,0x240d000f),
(0x8924c10,0x240d0005,0x240d000f),
(0x8924d10,0x240d0009,0x240d000f),
(0x88b4aa8,0x2404010d,0x24040125),
(0x88b4ab4,0x240700c0,0x240700a8),
(0x88b4aec,0x24040115,0x2404012d),
(0x88b4af8,0x240700b0,0x24070096),
(0x88b4b3c,0x24040115,0x2404012d),
(0x88b4b48,0x240700b0,0x24070096),
(0x8d466bc,0x0e2448a0,0x0e351aae),
]
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def patch(e):
    req(len(e)==3717056 and sha(e)==BEFORE,"EBOOT A07 mismatch")
    phoff=struct.unpack_from("<I",e,28)[0]
    ph=[struct.unpack_from("<8I",e,phoff+32*i) for i in range(4)]
    req(ph[-1]==(1,3713152,148134912,0,3768,3768,5,16),"segment mismatch")
    def offset(v):
        return next(fo+v-va for _,fo,va,_,sz,*_ in ph if va<=v<va+sz)
    out=bytearray(e)
    for addr,old,new in PATCHES:
        p=offset(addr);req(struct.unpack_from("<I",out,p)[0]==old,"instruction mismatch")
        struct.pack_into("<I",out,p,new)
    end=ph[-1][1]+ph[-1][4]
    req(end==0x38b738 and ph[-1][2]+ph[-1][4]==0x8d46ab8,"end mismatch")
    req(len(BLOB)==64 and sha(BLOB)=="75de050d831eb39d50aac9571a03d7680c0f10246c22ac42b6f22071443730d4","helper mismatch")
    headers=bytearray(e[phoff:phoff+128])
    struct.pack_into("<II",headers,112,ph[-1][4]+64,ph[-1][4]+64)
    out=out[:end]+BLOB
    newph=(len(out)+15)&~15;out.extend(bytes(newph-len(out)));out.extend(headers)
    struct.pack_into("<I",out,28,newph)
    req(len(out)==3717120 and sha(out)==AFTER,"target mismatch")
    return bytes(out)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("eboot",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();out=patch(a.eboot.read_bytes())
    with a.output.open("xb") as f:f.write(out)
    print(sha(out))
