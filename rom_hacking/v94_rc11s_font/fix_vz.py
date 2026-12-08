#!/usr/bin/env python3
"""Replace only v/z pixels with native ULUS10461 FontB glyphs.
Requires original US DLC locally, numpy and pinned JP candidate START.
No commercial asset redistribution. Keep all tables/metrics and other pixels.
"""
import hashlib, pathlib, struct, string, sys
import numpy as np
P=pathlib.Path
sys.path.insert(0,str(P(__file__).resolve().parent.parent/'start_jp'))
import start_jp_tool as st
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def atlas(b,w,h,header):
    need(len(b)==header+w*h//2,'atlas length')
    a=np.frombuffer(b[header:],np.uint8).reshape(h//8,w//32,8,16).transpose(0,2,1,3).reshape(h,w//2)
    p=np.empty((h,w),np.uint8);p[:,::2]=a&15;p[:,1::2]=a>>4;return p
def encode(p):
    h,w=p.shape
    return (p[:,::2]|(p[:,1::2]<<4)).reshape(h//8,8,w//32,16).transpose(0,2,1,3).tobytes()
def cell(pages,g):
    p,i=divmod(g,1296);y,x=divmod(i,36)
    return pages[p][14*y:14*y+14,14*x:14*x+14]
def index(c):
    b=c.encode('cp932')
    return b[0]-31 if len(b)==1 else 96+(b[0]-0x81 if b[0]<0xe0 else b[0]-0xe0+31)*192+b[1]-0x40
def alias(c):
    i=string.printable.index(c);return 0x2360+0x5c+i+int(0x5c+i>=0x7f)
def read(t,i):return struct.unpack_from('<H',t,2*i)[0]
def fix(start,english):
    ea=st.assets(st.decode(st.get(english,'start_us.lzs')))
    a=st.assets(st.decode(start))
    us=atlas(ea['FontB0000.txp'],512,128,80)
    names=['FontB0000.txp','FontB0001.txp']
    before=[atlas(a[n],512,512,1040) for n in names]
    pages=[x.copy() for x in before]
    proof=[]
    for c,expected in [('v',(135,2519,2543)),('z',(139,2520,2544))]:
        ui=index(chr(ord(c)+0xfee0));gid=read(ea['fontB.fnt'],ui)
        ai=index(c);fi=alias(c);ga=read(a['fontB.fnt'],ai);gf=read(a['fontB.fnt'],fi)
        need((gid,ga,gf)==expected,'glyph identities')
        need(read(a['fontB.ftd'],ai)==read(a['fontB.ftd'],fi)==0x700,'metric pin')
        g=cell([us],gid).copy();yy,xx=np.nonzero(g);dx=int(xx.min())
        need(dx==int(c=='v') and int(yy.min())==3 and int(yy.max())==12,'source bounds')
        # Preserve eight-pixel advance: normalize horizontal bearing, no resize.
        f0=np.zeros_like(g);f0[:,:14-dx]=g[:,dx:]
        aa=np.zeros_like(g);aa[1:]=f0[:-1]
        need(np.count_nonzero(g)==np.count_nonzero(f0)==np.count_nonzero(aa),'pixel loss')
        need(np.array_equal(f0[:,:14-dx],g[:,dx:]) and np.array_equal(aa[1:],f0[:-1]),'native shape')
        for tile,bitmap in [(ga,aa),(gf,f0)]:
            old=cell(before,tile);need(not np.array_equal(old,bitmap),'already patched')
            cell(pages,tile)[:]=bitmap
        proof.append(dict(character=c,us_index=ui,us_glyph=gid,ascii_glyph=ga,f0_glyph=gf,advance_px=8,horizontal_shift=-dx,ascii_vertical_shift=1,source_tile_sha256=sha(g.tobytes()),target_f0_tile_sha256=sha(f0.tobytes()),target_ascii_tile_sha256=sha(aa.tobytes())))
    changed={2519,2520,2543,2544}
    need(all(np.array_equal(cell(before,i),cell(pages,i)) for i in range(2592) if i not in changed),'other glyph changed')
    raw=st.decode(start);out=bytearray(raw);ix=st.index(raw)
    for n,p in zip(names,pages):
        s,e=ix[n];out[s:e]=a[n][:1040]+encode(p)
    out=bytes(out);newa=st.assets(out)
    need(all(a[n]==newa[n] for n in a if n!='FontB0001.txp'),'other assets changed')
    need(len(raw)==len(out),'decoded length')
    result=st.encode_like(start,raw,out)
    need(st.decode(result)==out,'compression roundtrip')
    return result,proof
