#!/usr/bin/env python3
"""Normalize v/z to native lowercase x-height and align colon baseline.
Input: RC11S START, already containing English v/z. No text/table changes."""
import hashlib, pathlib, struct, string, sys
import numpy as np
from PIL import Image
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'start_jp'))
import start_jp_tool as st
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def atlas(b):
    a=np.frombuffer(b[1040:],np.uint8).reshape(64,16,8,16).transpose(0,2,1,3).reshape(512,256)
    p=np.empty((512,512),np.uint8);p[:,::2]=a&15;p[:,1::2]=a>>4;return p
def encode(p):
    return (p[:,::2]|(p[:,1::2]<<4)).reshape(64,8,16,16).transpose(0,2,1,3).tobytes()
def cell(pages,g):
    p,i=divmod(g,1296);y,x=divmod(i,36)
    return pages[p][14*y:14*y+14,14*x:14*x+14]
def index(c):return ord(c)-31
def alias(c):
    i=string.printable.index(c);return 0x2360+0x5c+i+int(0x5c+i>=0x7f)
def bbox(g):
    y,x=np.nonzero(g);return (int(x.min()),int(y.min()),int(x.max()),int(y.max()))
def fix(start):
    raw=st.decode(start);a=st.assets(raw);ix=st.index(raw)
    names=['FontB0000.txp','FontB0001.txp']
    before=[atlas(a[n]) for n in names];pages=[x.copy() for x in before]
    def glyph(i):return struct.unpack_from('<H',a['fontB.fnt'],2*i)[0]
    def metric(i):return struct.unpack_from('<H',a['fontB.ftd'],2*i)[0]
    for c in 'acemn osuwx'.replace(' ',''):
        need(bbox(cell(before,glyph(alias(c))))==(0,4,6,12),'native x-height')
    proof=[]
    for c,ga,gf,old in [('v',2519,2543,(0,3,7,12)),('z',2520,2544,(0,3,6,12))]:
        need((glyph(index(c)),glyph(alias(c)))==(ga,gf),'identity')
        need(metric(index(c))==metric(alias(c))==0x700,'advance')
        g=cell(before,gf);need(bbox(g)==old,'old shape')
        x,y,X,Y=old
        # Area averaging retains antialiasing; constrain coverage to 4-bit alpha.
        ink=np.asarray(Image.fromarray(g[y:Y+1,x:X+1]*17).resize((7,9),Image.Resampling.BOX),dtype=np.uint16)
        new=np.zeros((14,14),np.uint8);new[4:13,:7]=((ink+8)//17).astype(np.uint8)
        need(bbox(new)==(0,4,6,12),'normalized shape')
        for tile in (ga,gf):
            proof.append(dict(glyph=tile,character=c,before=bbox(cell(before,tile)),after=bbox(new),sha256=sha(new.tobytes())))
            cell(pages,tile)[:]=new
    g=glyph(alias(':'));need(glyph(index(':'))==g==2521 and metric(alias(':'))==metric(index(':'))==0xb00,'colon identity')
    old=cell(before,g);need(bbox(old)==(0,2,2,10),'colon original')
    new=np.zeros_like(old);new[2:]=old[:-2]
    need(bbox(new)==(0,4,2,12) and np.count_nonzero(new)==np.count_nonzero(old),'colon alignment')
    proof.append(dict(glyph=g,character=':',before=bbox(old),after=bbox(new),sha256=sha(new.tobytes())))
    cell(pages,g)[:]=new
    changed={2519,2520,2521,2543,2544}
    need(all(np.array_equal(cell(before,i),cell(pages,i)) for i in range(2592) if i not in changed),'other glyphs')
    out=bytearray(raw)
    for n,pg in zip(names,pages):
        x,y=ix[n];out[x:y]=a[n][:1040]+encode(pg)
    out=bytes(out);na=st.assets(out)
    need(len(raw)==len(out) and all(a[n]==na[n] for n in a if n!='FontB0001.txp'),'other resources')
    result=st.encode_like(start,raw,out);need(st.decode(result)==out,'compression roundtrip')
    return result,proof
