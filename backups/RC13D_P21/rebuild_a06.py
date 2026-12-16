#!/usr/bin/env python3
"""P21 A06: contextual replacement of the newspaper tutorial option.
No text or control-flow shifts; keeps all earlier A05 corrections.
"""
import argparse, hashlib, pathlib, re, shutil, struct
BASE="ef15875777fb1bd072e275b56ba25a7417f7c2538b0e1df36b068cc56655f5c3"
TARGET="4300a1e4e0a2f5907d5f814051be0bedc64e8ebadbedd47aaa420a579666605b"
BEFORE="db3c6660948b747eb9f8e027e40b0262d82d7ddf75680c8eb2030fc628e7ad0a"
AFTER="78890470f74ecfb9aa878c2a34c811abf4a167e072f70d79adc514250a2ef6d5"
OFFSET=508264448
SIZE=3362798
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def enc(s):
    return b"".join(b"\xf0"+bytes([0xbb if c==" " else ord(c)+0x40 if "A"<=c<="Z" else ord(c)+5]) for c in s)
OLD=enc("Escuchar la explicaci")+b"\xf0C\xf0s"
NEW=enc("Escuchar el tutorial")+b"\xf0\xbb"*3
ANCHORS=(enc("Registro de colecci")+b"\xf0C\xf0s",enc("Registro demon")+b"\xf0B"+enc("aco"),enc("Enciclopedia"))
def edit_talk(dat):
    assert len(OLD)==len(NEW)==46
    out=bytearray(dat);found=[]
    for m in re.finditer(re.escape(OLD),dat):
        i=m.start()
        assert dat[i-4:i]==b"\x14\x01\x81E" and dat[i+46]==0
        window=dat[max(0,i-250):i]
        if all(x in window for x in ANCHORS) and window.find(ANCHORS[0])<window.find(ANCHORS[1])<window.find(ANCHORS[2]):
            out[i:i+46]=NEW;found.append(i)
    assert len(out)==len(dat)
    return bytes(out),found
def edit_pack(sp):
    assert len(sp)==SIZE and sha(sp)==BEFORE and sp[:8]==b"NISPACK\0"
    out=bytearray(sp);total=0;talks=0;untouched=0
    for i in range(struct.unpack_from("<I",sp,12)[0]):
        at=16+44*i;name=sp[at:at+32].split(b"\0")[0]
        off,n=struct.unpack_from("<II",sp,at+32)
        if name.startswith(b"talk"):
            dat=sp[off:off+n];new,found=edit_talk(dat)
            assert len(found)==3
            out[off:off+n]=new;total+=len(found);talks+=1
            untouched+=new.count(OLD)
            print(name.decode(),found)
    assert (talks,total,untouched)==(17,51,77) and sha(out)==AFTER
    return bytes(out)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("a05",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();assert not a.output.exists() and fsha(a.a05)==BASE
    with a.a05.open("rb") as f:f.seek(OFFSET);sp=f.read(SIZE)
    new=edit_pack(sp);tmp=a.output.with_name(a.output.name+".partial");assert not tmp.exists()
    try:
        shutil.copyfile(a.a05,tmp)
        with tmp.open("r+b") as f:f.seek(OFFSET);f.write(new)
        assert fsha(tmp)==TARGET;tmp.rename(a.output)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    print(TARGET)
if __name__=="__main__":main()
