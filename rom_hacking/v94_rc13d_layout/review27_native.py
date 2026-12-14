#!/usr/bin/env python3
"""P15B: native title and glyph fixes; geometry audit. Development only, no ISO writer."""
import hashlib, struct, json, argparse
from pathlib import Path

ISO_SHA="ab782b4acfaf7070f088848fe0f379c0238de2b7741cb2eaa22a0b1989904813"
ELF_SHA="766760f8b445656f5e7f5e25f28b49717f43bbdba44175072d748b4a13a2158f"
TILE_SHA="b4c655186ac93b99c193b44e36f2e64c6dba978d0af9d1f9bcfd86adce9bcf7b"
STUB=bytes.fromhex("d408083c0c5b08352148a00013000a2400000b9100002c910a006c150000000001000825ffff4a25f9ff40150100292500002c9103008015000000005845200aedff0525f712350a0000000048696a612064656c207265792064656d6f6e696f00000000")
SITE_OFFSETS=(1065356,1066008,1068692)
FO=0x18a4d0
VA=0x08d41000
OLD_SIZE=19136
RESIDENT_END=0x18f000
BANK_START=RESIDENT_END
IDS={40,175,226,780,781,788,814,815,816,817,871,933,941,974,977,997,998,999,1000,1001,1002,1003,1004,1005,1006,1007,1008,1009,1010,1011,1013,1015}

def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b,p): return struct.unpack_from("<I",b,p)[0]
def u16(b,p): return struct.unpack_from("<H",b,p)[0]
def put32(b,p,v): struct.pack_into("<I",b,p,v)
def file_sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(4<<20),b""): h.update(b)
    return h.hexdigest()

def patch_title(old):
    # Caller must pin exact P14 SHA. The P06 selector remains at 08d44bdc.
    need(len(old)==3713152 and old[:4]==b"\x7fELF","ELF length/magic")
    seg=u32(old,28)+64
    need(u32(old,seg+4)==FO and u32(old,seg+8)==VA,"resident segment identity")
    need((u32(old,seg+16),u32(old,seg+20))==(OLD_SIZE,OLD_SIZE),"P14 segment size")
    off=FO+OLD_SIZE
    need(len(STUB)==100 and off+len(STUB)<RESIDENT_END and not any(old[off:off+len(STUB)]),"resident capacity")
    need(old[0x18e0ac:0x18e0ac+8]==bytes.fromhex("d408083c344c0835"),"P06 selector")
    out=bytearray(old)
    for p in SITE_OFFSETS:
        need(old[p:p+4]==bytes.fromhex("f712350e"),"P06 callsite")
        out[p:p+4]=bytes.fromhex("b016350e")
    out[off:off+len(STUB)]=STUB
    put32(out,seg+16,OLD_SIZE+len(STUB));put32(out,seg+20,OLD_SIZE+len(STUB))
    need(out[RESIDENT_END:]==old[RESIDENT_END:],"banks altered")
    return bytes(out)

def pixel_offsets(g):
    page,cell=divmod(g,1296); row,col=divmod(cell,36)
    for y in range(row*14,row*14+14):
        for x in range(col*14,col*14+14):
            bx=x//2
            yield page,1040+((y//8)*16+bx//16)*128+(y%8)*16+bx%16,4*(x&1)
def tile(atlas,g):
    return bytes((atlas[p]>>shift)&15 for _,p,shift in pixel_offsets(g))
def bounds(t):
    q=[(i%14,i//14) for i,v in enumerate(t) if v]
    need(q,"blank tile")
    return min(x for x,y in q),min(y for x,y in q),max(x for x,y in q),max(y for x,y in q)

def patch_ellipsis(fnt,ftd,atlas):
    # 0x8163 -> index 131 -> native glyph 95. Move only its pixels down 5.
    need(len(fnt)==len(ftd)==23232 and len(atlas)==132112,"font geometry")
    need(u16(fnt,262)==95 and u16(ftd,262)==0x0101,"ellipsis mapping")
    old=tile(atlas,95)
    need(sha(old)==TILE_SHA and bounds(old)==(1,5,12,7),"ellipsis preimage")
    need(not any(old[9*14:]),"shift would clip pixels")
    new=bytes(5*14)+old[:9*14]
    need(bounds(new)==(1,10,12,12) and sorted(new)==sorted(old),"glyph pixels")
    out=bytearray(atlas)
    for v,(page,p,shift) in zip(new,pixel_offsets(95)):
        need(page==0,"atlas page")
        out[p]=(out[p]&~(15<<shift))|(v<<shift)
    need(tile(out,95)==new,"written tile")
    for g in range(1296):
        if g!=95: need(tile(out,g)==tile(atlas,g),"neighbor glyph")
    return bytes(out)

def panel(widths,anchor="center",left=8,right=472,pad=8):
    need(widths and all(isinstance(w,int) and w>=0 for w in widths),"measured widths")
    w=max(widths)+2*pad
    need(0<=left<right<=480 and pad>=0 and w<=right-left,"requires reflow; no clipping")
    need(anchor in ("center","left","right"),"anchor")
    x={"center":left+(right-left-w)//2,"left":left,"right":right-w}[anchor]
    return x,w

def columns(label_widths,value_widths,reserve,left,right,gap=8):
    need(len(label_widths)==len(value_widths)>0 and 0<=left<right<=480 and gap>=0,"columns")
    need(all(0<=v<=reserve for v in value_widths),"value exceeds reservation")
    boundary=right-reserve-gap
    need(all(0<=w<=boundary-left for w in label_widths),"label exceeds column")
    return [(left,right-v) for v in value_widths]

def scan_sites(elf):
    # Known exact sequence from P12/P13. Candidates only, not universal patches.
    sites=[]
    for p in range(100,0x162000-8,4):
        if (u32(elf,p-8),u32(elf,p),u32(elf,p+4))!=(0x0e244856,0x0e2448e8,0x00402021): continue
        i=u32(elf,p-4)-0x24040000
        if i in IDS: sites.append({"id":i,"file_offset":p,"address":hex(0x08803fac+p),"before":elf[p:p+8].hex()})
    return sites

def decode(b):
    need(b[:4]==b"dat\0" and u32(b,8)==len(b)-4 and 0<u32(b,4)<64<<20,"LZS")
    n=u32(b,4);m=b[12];o=bytearray();i=16
    while i<len(b):
        c=b[i];i+=1
        if c!=m: o.append(c);continue
        need(i<len(b),"escape")
        d=b[i];i+=1
        if d==m:o.append(m);continue
        need(i<len(b),"length")
        k=b[i];i+=1;d-=int(d>m)
        need(0<d<=len(o) and k>0 and len(o)+k<=n,"backref")
        o.extend((o[-d:]*((k+d-1)//d))[:k])
    need(len(o)==n,"decoded length")
    return bytes(o)

def members(raw):
    n=u32(raw,0);base=16+32*n;p=base;out={}
    need(0<n<=256 and base<=len(raw),"directory")
    for i in range(n):
        off=16+32*i;e=base+u32(raw,off)
        name=raw[off+4:off+32].split(b"\0")[0].decode("ascii")
        need(name not in out and p<=e<=len(raw),"member")
        out[name]=raw[p:e];p=e
    need(p==len(raw),"archive tail")
    return out

def ranges(a,b):
    need(len(a)==len(b),"diff size")
    out=[];i=0
    while i<len(a):
        if a[i]==b[i]:i+=1;continue
        j=i+1
        while j<len(a) and a[j]!=b[j]:j+=1
        out.append([i,a[i:j].hex(),b[i:j].hex()]);i=j
    return out

def prepare(iso):
    need(iso.stat().st_size==862767104 and file_sha(iso)==ISO_SHA,"exact P14 ISO required")
    with iso.open("rb") as f:
        f.seek(859052032);elf=f.read(3713152)
        f.seek(52920);h=f.read(8);n=u32(h,0)
        need(0<n<=5012594 and n==int.from_bytes(h[4:],"big"),"START length")
        f.seek(511639552);s=f.read(n)
    need(sha(elf)==ELF_SHA,"P14 ELF SHA")
    m=members(decode(s))
    newelf=patch_title(elf)
    atlas=m["FontB0000.txp"]
    newatlas=patch_ellipsis(m["fontB.fnt"],m["fontB.ftd"],atlas)
    return {"version":"RC13D-P15B development","source_iso":ISO_SHA,
            "elf":{"before":sha(elf),"after":sha(newelf),"ranges":ranges(elf,newelf)},
            "FontB0000.txp":{"before":sha(atlas),"after":sha(newatlas),"ranges":ranges(atlas,newatlas)},
            "geometry_candidates":scan_sites(elf),"runtime_certified":False,"release_allowed":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("iso",type=Path);p.add_argument("report",type=Path)
    a=p.parse_args();result=prepare(a.iso)
    with a.report.open("x",encoding="utf8") as f:json.dump(result,f,indent=2)
