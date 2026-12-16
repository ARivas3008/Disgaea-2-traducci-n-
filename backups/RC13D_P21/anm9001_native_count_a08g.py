#!/usr/bin/env python3
"""A08G experimental: five full-phrase native sprites, unchanged ANM layout."""
import hashlib, struct
from anm9001_fixed_graph import COORDS, unpack_atlas, pack_atlas, pack, require
ORIGINAL="9e15e7d942d64e4a0df066d07ab33a78050c98c8aaa23098313fb0015414175f"
TARGET="e4a56e0644d3ad19388e4a1c0f10d90bbeaed1664bd40357fcba345f27e68798"
TEXT=("TU TURNO","TURNO ENEMIGO","FIN DE LA PARTIDA","INICIO DE FASE","FASE SUPERADA")
SELECT=(6,21,35,51,67,83,99)
ANCHORS=(-3,-4,-11,13,16,16,16)
def sha(b):return hashlib.sha256(b).hexdigest()
def compose(b):
    require(sha(b)==ORIGINAL,"JP ANM mismatch")
    h=struct.unpack_from("<10H",b);o=struct.unpack_from("<10I",b,20)
    require(h==(9001,7,109,1377,1,1,18,293,2,0),"native header")
    def rows(i,f):return list(struct.iter_unpack(f,b[o[i]:o[i+1]]))
    groups=rows(0,"<4H");frames=rows(1,"<6H");co=rows(2,"<6H")
    rect=rows(5,"<8H");tr=rows(6,"<8h")
    atlas=unpack_atlas(b[o[8]+60:]);glyph={}
    for ch,(x,y,w,z) in COORDS.items():
        lo=min(i for i in range(w) if any(atlas[j][x+i] for j in range(y,y+z)))
        hi=max(i for i in range(w) if any(atlas[j][x+i] for j in range(y,y+z)))+1
        glyph[ch]=[r[x+lo:x+hi] for r in atlas[y:y+z]]
    outatlas=[bytearray(256) for _ in range(96)]
    for y in range(64,80):outatlas[y][136:152]=atlas[y][136:152]
    newrect=list(rect);tiles=[]
    for i,(text,y) in enumerate(zip(TEXT,(0,16,32,48,80))):
        sprite=[bytearray() for _ in range(32)]
        for j,ch in enumerate(text):
            for k,r in enumerate(sprite):
                if ch==" ":r.extend(bytes(10))
                else:
                    if j and text[j-1]!=" ":r.extend(bytes(4))
                    r.extend(glyph[ch][k])
        origw=len(sprite[0]);visible=min(236,origw);w=(visible+11)//8*8
        for yy in range(16):
            outatlas[y+yy][2:2+visible]=bytes(sprite[yy*2+1][(2*x+1)*origw//(2*visible)] for x in range(visible))
        newrect[i+1]=(0,0,0,y,w,16,0,0);tiles.append((w,origw,visible))
    newrect[6]=(0,0,160,64,16,16,0,0)
    require(not any(any(r[160:176]) for r in outatlas[64:80]),"blank tile")
    tracks=set()
    for i,(end,*_) in enumerate(groups):
        start=0 if i==0 else groups[i-1][0]+1
        tracks.update(range(start+2,end-3))
    letters={k for f in tracks for k in range(frames[f][0],frames[f][0]+frames[f][1])}
    require(all(co[k][0] not in (0,10,11) for k in letters),"letter track")
    protected={r[1] for k,r in enumerate(co) if k not in letters}
    free=[i for i in range(len(tr)) if i not in protected]
    newco=list(co);newtr=list(tr);alloc={}
    for k in letters:newco[k]=(6,*co[k][1:])
    for i,f in enumerate(SELECT):
        tile=min(i,4);w,origw,visible=tiles[tile]
        a,n,*_=frames[f]
        for k in range(a,a+n):
            r=co[k];v=tr[r[1]]
            if v[2]<=0:continue
            t=list(v);t[0]=w//2;t[1]=8;t[2]=round(v[2]*origw/visible);t[3]=v[3]*2
            if abs(t[6])<1024:t[6]-=ANCHORS[i]
            t=tuple(t)
            if t not in alloc:
                ix=free[len(alloc)];alloc[t]=ix;newtr[ix]=t
            newco[k]=(tile+1,alloc[t],*r[2:])
    require(len(alloc)==18,"transform inventory")
    out=bytearray(b)
    out[o[2]:o[3]]=pack("<6H",newco)
    out[o[5]:o[6]]=pack("<8H",newrect)
    out[o[6]:o[7]]=pack("<8h",newtr)
    out[o[8]+60:]=pack_atlas(outatlas)
    require(len(out)==len(b) and out[:o[2]]==b[:o[2]],"native header/graph")
    require(out[o[3]:o[5]]==b[o[3]:o[5]] and out[o[7]:o[8]+60]==b[o[7]:o[8]+60],"texture metadata")
    require(all(newco[k]==r and newtr[r[1]]==tr[r[1]] for k,r in enumerate(co) if k not in letters),"nonletter changes")
    require(newrect[10:12]==rect[10:12],"stripes")
    require(all(r[2:]==newco[k][2:] for k,r in enumerate(co)),"timing and flags")
    require(sha(out)==TARGET,"target hash")
    return bytes(out)
