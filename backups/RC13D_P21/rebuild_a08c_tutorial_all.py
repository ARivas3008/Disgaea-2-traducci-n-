#!/usr/bin/env python3
"""A08C: extend the tutorial-option terminology to every matching game-base NPC.
Inputs: authenticated A06/A08B SCRIPTPACK; no game assets embedded.
"""
import argparse, gzip, hashlib, pathlib, re, struct
BEFORE="78890470f74ecfb9aa878c2a34c811abf4a167e072f70d79adc514250a2ef6d5"
AFTER="1e87b7d03de2d299e334b6dc7825c1bc4946b6e314369e5369ab7d55dd43e3f5"
DELTA="950e0a66546ed463a3550aa19c7a7f9a326a2fc4a47307fa83c56f686fa497c9"
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def enc(s):
    return b"".join(b"\xf0"+bytes([0xbb if c==" " else ord(c)+0x40 if "A"<=c<="Z" else ord(c)+5]) for c in s)
OLD=enc("Escuchar la explicaci")+b"\xf0C\xf0s"
NEW=enc("Escuchar el tutorial")+b"\xf0\xbb"*3
CONTEXTS=(enc("Entrar en la asamblea"),enc("Recoger acusaciones"),enc("Cambiar de color"))
def edit(sp):
    req(len(sp)==3362798 and sha(sp)==BEFORE and sp[:8]==b"NISPACK\0","SCRIPTPACK preimage")
    req(len(OLD)==len(NEW)==46 and sp.count(OLD)==77 and sp.count(NEW)==51,"option inventory")
    n=struct.unpack_from("<I",sp,12)[0];req(n==34,"member count")
    out=bytearray(sp);positions=[];counts=[0,0,0];talks=0
    for i in range(n):
        t=16+44*i;name=sp[t:t+32].split(b"\0")[0];off,size=struct.unpack_from("<II",sp,t+32)
        req(16+44*n<=off<=len(sp) and size<=len(sp)-off,"member extent")
        b=sp[off:off+size]
        hits=list(re.finditer(re.escape(OLD),b))
        if not hits:continue
        req(name.startswith(b"talk") and name.endswith(b"_jp.dat"),"unexpected member")
        talks+=1
        for m in hits:
            p=m.start()
            req(b[p-4:p]==b"\x14\x01\x81E" and b[p+46:p+47]==b"\0","unexpected option control")
            prior=list(re.finditer(rb"(?:\xf0.){3,}",b[max(0,p-120):p]))
            req(bool(prior) and prior[-1].group() in CONTEXTS,"unexpected menu context")
            counts[CONTEXTS.index(prior[-1].group())]+=1
            at=off+p;positions.append(at);out[at:at+46]=NEW
    req(talks==17 and counts==[30,30,17] and len(set(positions))==77,"context inventory")
    positions.sort();req(all(b-a>=46 for a,b in zip(positions,positions[1:])),"overlap")
    req(len(out)==len(sp) and out.count(OLD)==0 and out.count(NEW)==128 and sha(out)==AFTER,"target verification")
    d=bytearray(b"D2DP1\0");at=0
    for pos in positions:
        req(sp[at:pos]==out[at:pos],"unrelated bytes changed")
        if pos>at:d+=b"\1"+struct.pack("<QI",at,pos-at)
        d+=b"\2"+struct.pack("<I",46)+NEW;at=pos+46
    req(sp[at:]==out[at:],"unrelated tail changed")
    if at<len(sp):d+=b"\1"+struct.pack("<QI",at,len(sp)-at)
    d+=b"\0"
    return bytes(out),gzip.compress(d,mtime=0)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scriptpack",type=pathlib.Path);p.add_argument("delta",type=pathlib.Path)
    a=p.parse_args();out,d=edit(a.scriptpack.read_bytes())
    with a.delta.open("xb") as f:f.write(d)
    print("128/128 options; target SHA",sha(out),"delta SHA",sha(d))
