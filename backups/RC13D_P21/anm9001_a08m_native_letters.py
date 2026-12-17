#!/usr/bin/env python3
"""Native ANM 9001 letter tracks. Original atlas and palette unchanged."""
import hashlib, struct
PHRASES=("TU TURNO","TURNO ENEMIGO","FIN DE LA PARTIDA","INICIO DE FASE","FASE SUPERADA")
ORIGINAL="9e15e7d942d64e4a0df066d07ab33a78050c98c8aaa23098313fb0015414175f"
def pack(fmt,rows):return b"".join(struct.pack(fmt,*r) for r in rows)
def compose(original):
    assert hashlib.sha256(original).hexdigest()==ORIGINAL
    h=list(struct.unpack_from("<10H",original));o=struct.unpack_from("<10I",original,20)
    def rows(i,f):return list(struct.iter_unpack(f,original[o[i]:o[i+1]]))
    groups,frames,co,rect,tr=[rows(i,f) for i,f in ((0,"<4H"),(1,"<6H"),(2,"<6H"),(5,"<8H"),(6,"<8h"))]
    atlas=[bytearray(256) for _ in range(96)];raw=original[o[8]+60:];i=0
    for by in range(0,96,8):
        for bx in range(0,256,32):
            for y in range(by,by+8):
                for x in range(bx,bx+32,2):
                    v=raw[i];i+=1;atlas[y][x]=v&15;atlas[y][x+1]=v>>4
    # Native A,C,E,G,L,M,N,O,P,R,S,T,U already have rectangles.
    ids={"P":1,"L":2,"A":3,"E":5,"R":6,"T":7,"U":8,"N":9,"M":12,"G":13,"O":14,"S":16,"C":17}
    # Y and V slots are not used by Spanish; preserve all native pixel data.
    for c,slot,x in (("D",4,64),("F",15,128),("I",18,224)):
        q=(0,0,x,0,32,32,0,0)
        if slot==len(rect):rect.append(q)
        else:rect[slot]=q
        ids[c]=slot
    assert len(rect)==19
    def ink(c):
        _,_,x,y,w,z,_,_=rect[ids[c]]
        lit=[i for i in range(w) if any(atlas[j][x+i] for j in range(y,y+z))]
        assert lit
        return lit[0],lit[-1]+1,w
    def layout(text):
        pos=[];at=0
        for c in text:
            if c==" ":at+=10;continue
            lo,hi,w=ink(c)
            pos.append((c,at-lo+w//2,w))
            at+=hi-lo+3
        width=at-3
        return [(c,round(x-width/2),w) for c,x,w in pos],width
    newgroups=[];newframes=[];newco=[];newtr=list(tr);index={t:i for i,t in enumerate(tr)}
    audit=[]
    def transform_id(t):
        if t not in index:index[t]=len(newtr);newtr.append(t)
        return index[t]
    for gi,g in enumerate(groups):
        first=0 if gi==0 else groups[gi-1][0]+1
        oldslots=list(range(first+2,g[0]-3))
        text=PHRASES[min(gi,4)]
        lay,width=layout(text)
        # Each glyph has its own track. Map across native timing templates in order.
        plans=[(j,None) for j in range(first,first+2)]
        plans += [(oldslots[round(i*(len(oldslots)-1)/max(1,len(lay)-1))],spec) for i,spec in enumerate(lay)]
        plans += [(j,None) for j in range(g[0]-3,g[0]+1)]
        start=len(newframes);mapping={}
        for i,(j,spec) in enumerate(plans):mapping.setdefault(j,start+i)
        newgroups.append((start+len(plans)-1,g[1],g[2],start+len(plans) if gi<6 else g[3]))
        for i,(j,spec) in enumerate(plans):
            a,n,c,d,e,flag=frames[j]
            keys=co[a:a+n] if n else []
            if spec:
                letter,x,w=spec
                src=[tr[r[1]] for r in keys]
                if gi<6:
                    settle=next(k for k,t in enumerate(src) if t[2]==100)
                    anchor=src[settle-1][6]
                    # Preserve the common native entrance path, then translate the
                    # flip/exit path relative to its original pivot. Full-scale
                    # keys settle at the new letter position. Scale signs unchanged.
                    flip=next((k for k,t in enumerate(src[:settle]) if t[2]!=-100),settle)
                else:
                    settle=flip=0;anchor=src[0][6]
                outkeys=[]
                for k,(r,v) in enumerate(zip(keys,src)):
                    t=list(v);t[0]=w//2
                    if gi==6:
                        if abs(v[6])<1024:t[6]=v[6]+x-anchor
                    elif v[2]==100:
                        t[6]=x;t[7]=0
                    elif k<flip:
                        # keep initial shared travel; progressively match destination
                        t[6]=round(v[6]+(x-anchor)*k/max(1,flip))
                    else:
                        t[6]=v[6]+x-anchor
                    outkeys.append((ids[letter],transform_id(tuple(t)),*r[2:]))
                assert [r[2:] for r in outkeys]==[r[2:] for r in keys]
                assert all(newtr[r[1]][2:6]==v[2:6] for r,v in zip(outkeys,src))
                keys=outkeys
                assert all(r[0]==ids[letter] for r in keys)
            aa=len(newco) if n else a
            newco.extend(keys)
            # Native root selects first letter, and linked tracks chain in order.
            if i==1:c=start+2
            elif c!=65535:c=mapping[c]
            if d!=65535:d=start+i+1
            newframes.append((aa,n,c,d,e,flag))
        assert len(lay)==len(text.replace(" ",""))
        audit.append({"group":gi,"text":text,"letters":len(lay),"native_tracks":len(oldslots),"width":width})
    # Pad ONLY unreferenced composition records to maintain native 16-byte alignment.
    def parts():
        return [pack("<4H",newgroups),pack("<6H",newframes),pack("<6H",newco),bytearray(original[o[3]:o[4]]),bytearray(original[o[4]:o[5]]),pack("<8H",rect),pack("<8h",newtr),original[o[7]:o[8]]]
    for _ in range(8):
        if (64+sum(map(len,parts()))+len(original[o[8]:]))%16==0:break
        newco.append(co[0])
    pp=parts();oo=[60]
    for piece in pp:oo.append(oo[-1]+len(piece))
    shift=oo[8]-o[8]
    assert shift%16==0
    for i in range(h[4]):
        q=8*i+4;struct.pack_into("<I",pp[3],q,struct.unpack_from("<I",pp[3],q)[0]+shift)
    for i in range(h[5]):
        q=12*i+8;v=struct.unpack_from("<I",pp[4],q)[0]
        if v:struct.pack_into("<I",pp[4],q,v+shift)
    h[2:4]=len(newframes),len(newco);h[6:8]=len(rect),len(newtr)
    result=struct.pack("<10H",*h)+struct.pack("<10I",*oo,o[9])+b"".join(pp)+original[o[8]:]
    assert (len(result)+4)%16==0 and result[oo[8]-4:]==original[o[8]-4:]
    assert all(r[0]<len(rect) and r[1]<len(newtr) for r in newco)
    assert all((r[0]==65535 or r[0]+r[1]<=len(newco)) and all(j==65535 or j<len(newframes) for j in r[2:4]) for r in newframes)
    # Verify all groups traverse precisely their own tracks in a native linked list.
    for gi,g in enumerate(newgroups):
        start=0 if gi==0 else newgroups[gi-1][0]+1
        j=newframes[start+1][2];seen=[]
        while j!=65535:
            assert start+2<=j<=g[0]-1 and j not in seen
            seen.append(j);j=newframes[j][3]
        assert len(seen)==audit[gi]["letters"]+3
        assert [newco[newframes[j][0]][0] for j in seen[:-3]]==[ids[c] for c in audit[gi]["text"].replace(" ","")]
    return result,audit
