#!/usr/bin/env python3
"""Static regression probe for A09D; no ISO changes or game-resource exports.
Usage: python audit_regressions.py A09D.iso [--approved-png p004_sys5.png]
Requires Pillow only for the optional manual PNG check.
"""
import argparse, collections, hashlib, json, mmap, re, struct
from pathlib import Path

JP_SHA = "afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
BASE_SHA = "716d1918cdbbfe3631b6a689c52f4314ea39ed59b36c78f7495bf1461e61a2c0"
BIAS = 0x08803fac
STAT = {b"HP":b"PV", b"SP":b"PH", b"ATK":b"ATQ", b"HIT":b"PRE", b"SPD":b"VEL"}
TOKEN = re.compile(rb"(?<![A-Za-z0-9_])(?:HP|SP|ATK|HIT|SPD)(?![A-Za-z0-9_])")

def h(data): return hashlib.sha256(data).hexdigest()
def u32(data, offset): return struct.unpack_from("<I", data, offset)[0]
def iso_files(data):
    def directory(offset):
        n = data[offset]
        a = data[offset:offset+n]
        return u32(a, 2),u32(a, 10),a[25],a[33:33+a[32]]
    def walk(lba, size, parent):
        p,end=lba*2048,lba*2048+size
        while p<end:
            n=data[p]
            if not n:
                p=(p//2048+1)*2048;continue
            l,s,flags,name=directory(p);p+=n
            if name in (b"\0",b"\1"):continue
            name=parent+"/"+name.decode("ascii").split(";")[0]
            if flags&2:yield from walk(l,s,name)
            else:yield name,(l*2048,s)
    l,s,_,_=directory(16*2048+156)
    return dict(walk(l,s,""))

def lzs(data):
    size,packed=struct.unpack_from("<II",data,4)
    assert packed==len(data)-4
    mark=data[12];i=16;out=bytearray()
    while i<len(data):
        a=data[i];i+=1
        if a!=mark:out.append(a);continue
        b=data[i];i+=1
        if b==mark:out.append(mark);continue
        n=data[i];i+=1;b-=b>mark
        assert 0<b<=len(out) and n>0
        out.extend((out[-b:]*((n+b-1)//b))[:n])
    assert len(out)==size
    return bytes(out)

def members(data):
    n=u32(data,0);p=header=16+32*n
    for i in range(n):
        o=16+32*i;end=header+u32(data,o)
        name=data[o+4:o+32].split(b"\0")[0].decode("ascii")
        assert p<=end<=len(data)
        yield name,data[p:end];p=end
    assert p==len(data)

def db_records(data):
    p=8;res=[]
    for _ in range(1105):
        q=data.index(0,p);assert data[q:q+2]==b"\0\0"
        res.append(data[p:q]);p=q+2
    assert not any(data[p:])
    return res

def candidate_words(elf):
    def word(va):return u32(elf,va-BIAS)
    # Header 907: localized width routine already present, direct ASCII string.
    facts={
        "reward_db_lookup":(0x0891db40,0x2404038b),
        "reward_legacy_width_call":(0x0891db50,0x0e2448e8),
        "reward_frame_width":(0x0891db58,0x24030096),
        "reward_center_origin":(0x0891db70,0x24440013),
        "total_width":(0x088d6138,0x2409005a),
        "total_height":(0x088d613c,0x240a0018),
        "damage_width":(0x088d6188,0x2409004e),
        "damage_height":(0x088d618c,0x240a001c),
        "damage_y":(0x088d6180,0x240700e7),
    }
    out={}
    for name,(addr,expected) in facts.items():
        actual=word(addr);assert actual==expected,(name,hex(actual))
        out[name]={"va":hex(addr),"word":hex(actual)}
    return out

def width_upper(text,elf):
    table=elf[0x08912350-BIAS:0x08912350-BIAS+160];w=i=0
    while i<len(text):
        c=text[i];i+=1
        if c==240:
            assert i<len(text);c=text[i]+64;i+=1
        elif c>=128:
            i+=1;w+=15;continue
        w+=(table[c//2]>>(4*(c%2)))&15
    return w

def scan(name,data):
    # Null-delimited, ASCII-majority candidate records. Not an automatic replacement.
    records=collections.defaultdict(list)
    for m in TOKEN.finditer(data):
        off=m.start();a=max(data.rfind(b"\0", max(0,off-90),off)+1,off-90,0)
        z=data.find(b"\0",m.end(),min(len(data),off+120))
        if z<0:z=min(len(data),off+120)
        s=data[a:z]
        if len(s)<3 or sum(32<=b<127 for b in s)<.68*len(s):continue
        records[a].append({"at":hex(off),"before":m[0].decode(),"proposed":STAT[m[0]].decode()})
    return {"resource":name,"candidate_records":len(records),"candidates":[{"record_offset":hex(k),"tokens":v} for k,v in sorted(records.items())]}

def tile_4bit_swizzled(data,x0,y0,w,h):
    W,H,K=struct.unpack_from("<HHH",data)
    assert K==16 and W%32==H%8==0
    pixels=data[-W*H//2:];stride=W//2
    out=[]
    for y in range(y0,y0+h):
        for x in range(x0,x0+w):
            bx=x//2
            i=(y//8)*(stride//16)*128 + (bx//16)*128 + (y%8)*16 + bx%16
            out.append((pixels[i]>>(4*(x%2)))&15)
    return bytes(out)

def main():
    p=argparse.ArgumentParser();p.add_argument("iso",type=Path);p.add_argument("--approved-png",type=Path);p.add_argument("--original",type=Path)
    a=p.parse_args()
    with a.iso.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as data:
        sha=h(data);assert sha==BASE_SHA,"not the audited A09D build"
        files=iso_files(data)
        def get(path):
            o,n=files[path];return data[o:o+n]
        pre="/PSP_GAME/USRDIR/"
        elf=get("/PSP_GAME/SYSDIR/EBOOT.BIN")
        st=dict(members(lzs(get(pre+"START_JP.LZS"))))
        vm=dict(members(lzs(get(pre+"START_VM_JP.LZS"))))
        db=db_records(st["InProgramTxtDB.dat"])
        assert db[907]==b"Lista de premios"
        assert [db[i] for i in (43,44,45,48,49)]==list(STAT)[:3]+[b"SPD",b"HIT"]
        labels=[43,44,45,48,49,117,284,291,318,320,893,894,900,907]
        data_sources=[("EBOOT.BIN",elf)]+[(k,st[k]) for k in ("InProgramTxtDB.dat","HABIT.dat","charhelp.dat","mitem.dat","magic.dat")]+[(k,vm[k]) for k in ("darksun1.dat","darksun2.dat","judgment.dat")]
        # Reward's legacy ascii metric is 15 pixels for visible non-space ASCII; spaces 7.
        legacy=sum(7 if c==32 else 15 for c in db[907])
        upper=width_upper(db[907],elf)
        out={"base_sha256":sha,"db_record_count":len(db),
             "db_ids":labels,"mips_verified":candidate_words(elf),
             "reward":{"legacy_px":legacy,"proportional_upper_px":upper,
                       "legacy_x":19+int((150-legacy)/2),
                       "proportional_minimum_x":19+int((150-upper)/2),
                       "candidate_call":{"va":"0x0891db50","old":"0x0e2448e8","new":"0x0e2448a0",
                       "status":"not installed, dynamic proof required"}},
             "damage":{"src_total":[120,18],"dst_total":[90,24],"src_damage":[104,18],"dst_damage":[78,28],
                       "manual_crop_proposed":[98,67,100,27],
                       "status":"native asset + UV relocation required"},
             "asset_hashes":{k:h(vm[k]) for k in ["sys5.txp","number.txp","item.txp"]},
             "terminology_candidates":[scan(k,b) for k,b in data_sources],
             "scope":"static, exact A09D ISO, no DLC variant or live scene tested"}
        out["geo"]={"color_width_upper":{i:width_upper(db[i],elf) for i in range(318,326)},
                    "effect_width_upper":{i:width_upper(db[i],elf) for i in range(282,318)}}
        if a.original:
            with a.original.open("rb") as j,mmap.mmap(j.fileno(),0,access=mmap.ACCESS_READ) as jp:
                assert h(jp)==JP_SHA
                jo,jn=iso_files(jp)[pre+"START_VM_JP.LZS"]
                native=dict(members(lzs(jp[jo:jo+jn])))["number.txp"]
                current=vm["number.txp"]
                out["mv_original_compare"]={
                    "rect":[0,144,36,12],
                    "indices_equal":tile_4bit_swizzled(native,0,144,36,12)==tile_4bit_swizzled(current,0,144,36,12),
                    "palette_and_header_equal":native[:-32768]==current[:-32768],
                    "interpretation":"MV tile itself unchanged; check background quad, UV or blending instead of redrawing."
                }
        if a.approved_png:
            from PIL import Image
            im=Image.open(a.approved_png).convert("RGBA")
            assert im.size==(256,128)
            out["approved_png"]={"sha256":h(a.approved_png.read_bytes()),"dimensions":list(im.size),"damage_crop":list(im.crop((98,67,198,94)).size)}
        print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=="__main__":main()
