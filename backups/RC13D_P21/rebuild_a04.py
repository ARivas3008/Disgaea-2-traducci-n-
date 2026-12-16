#!/usr/bin/env python3
"""P21-A04: targeted UI geometry and launch measurement from exact A03.
Experimental; preserves all existing text and game resources. No visual approval.
"""
import argparse, hashlib, pathlib, shutil, struct
BASE="e70b608b42196194ae972081e707bca3c4950052af31eb2612f4f8865e531a5d"
TARGET="7547b121460745b451483e1f42b71e9b48e0d1c815ae06595264564d260cc6f1"
EOFF=859052032
SIZE_FIELD=49314
SIZE=862769152
OLD_ELF="17b253ae87c30c573464e6552abc00f7e3da12a30ed9f5aed1c10dca0447b7bc"
NEW_ELF="13c1890c80a87075f41259d4b5c6dcacb4ac3e6686a614230e2f0f6c2ddf9cdf"
# File offsets and exact MIPS word preimages; no global renderer modification.
PATCHES=(
 (0x1213d0,0x240400f7,0x240400cd),(0x1215a8,0x240400f7,0x240400cd), # counter P3/P4
 (0x120b58,0x240401c4,0x240401bc), # common numeric right anchor P1/P2
 (0xb0afc,0x24040163,0x2404010d),(0xb0b08,0x2407006a,0x240700c0), # launch box
 (0xb0b40,0x2404016b,0x24040115),(0xb0b4c,0x2407005a,0x240700b0),
 (0xb0b90,0x2404016b,0x24040115),(0xb0b9c,0x2407005a,0x240700b0),
 (0x115768,0x24040182,0x24040162),(0x1157a8,0x24040182,0x24040162),
 (0x1157ac,0x24040182,0x24040162),(0x1157b8,0x2407004b,0x2407006b),
 (0x115848,0x2407004b,0x2407006b),(0x1157e0,0x2404018a,0x2404016a),
 (0x115814,0x2404018a,0x2404016a),(0x115870,0x2404018a,0x2404016a),
 (0x1158a8,0x2404018a,0x2404016a),(0x1158dc,0x2404018a,0x2404016a), # two shop variants
 (0xb0b54,0x0e24490e,0x0e351999),(0xb0ba4,0x0e24490e,0x0e351999), # launch-specific clone
)
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def patch_elf(e):
    assert len(e)==3715952 and sha(e)==OLD_ELF
    phoff=struct.unpack_from("<I",e,28)[0]
    ph=[struct.unpack_from("<8I",e,phoff+i*32) for i in range(4)]
    assert ph[-1]==(1,3713152,148134912,0,2660,2660,5,16)
    end=ph[-1][1]+ph[-1][4];va=ph[-1][2]+ph[-1][4]
    assert end==0x38b2e4 and va==0x08d46664
    baseva=0x08804000-0x54
    helper=bytearray(e[0x08912438-baseva:0x089124ec-baseva])
    assert len(helper)==180 and sha(helper)=="ee46158cfa46e0da375d145eefc2c9614d41a7a84a0835540be98a80a0b1dd93"
    # Same wrapper, but call proportional measurement 0x08912280 instead of old 0x08912214.
    off=0x08912490-0x08912438
    assert struct.unpack_from("<I",helper,off)[0]==0x0e244885
    struct.pack_into("<I",helper,off,0x0e2448a0)
    assert sha(helper)=="a1730f8e93b5c70c16fb09214371af8e63cb90f89a1694fa01840cffad3b5afe"
    out=bytearray(e)
    for o,a,b in PATCHES:
        assert struct.unpack_from("<I",out,o)[0]==a
        struct.pack_into("<I",out,o,b)
    headers=bytearray(e[phoff:phoff+128])
    struct.pack_into("<II",headers,112,ph[-1][4]+len(helper),ph[-1][4]+len(helper))
    out=out[:end]+helper
    newph=(len(out)+15)&~15
    out.extend(bytes(newph-len(out)));out.extend(headers)
    struct.pack_into("<I",out,28,newph)
    restore=bytearray(out[:end])
    struct.pack_into("<I",restore,28,phoff)
    for o,a,b in PATCHES:struct.pack_into("<I",restore,o,a)
    assert restore==e[:end] and out[end:end+len(helper)]==helper
    assert len(out)==3716128 and EOFF+len(out)<=SIZE and sha(out)==NEW_ELF
    return bytes(out)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("a03",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();assert not a.output.exists() and a.a03.stat().st_size==SIZE and fsha(a.a03)==BASE
    with a.a03.open("rb") as f:
        f.seek(EOFF);e=f.read(3715952)
        f.seek(SIZE_FIELD);assert f.read(8)==struct.pack("<I",len(e))+struct.pack(">I",len(e))
    out=patch_elf(e);tmp=a.output.with_name(a.output.name+".partial");assert not tmp.exists()
    try:
        shutil.copyfile(a.a03,tmp)
        with tmp.open("r+b") as f:
            f.seek(EOFF);f.write(out)
            f.seek(SIZE_FIELD);f.write(struct.pack("<I",len(out))+struct.pack(">I",len(out)))
        assert tmp.stat().st_size==SIZE and fsha(tmp)==TARGET
        tmp.rename(a.output)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    print(TARGET)
if __name__=="__main__":main()
