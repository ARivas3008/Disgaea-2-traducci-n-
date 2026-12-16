#!/usr/bin/env python3
"""Experimental ANM 9001: preserve original track graph and full Spanish text.
No game assets embedded. Input must be the original native block.
"""
import hashlib, struct
ORIGINAL = "9e15e7d942d64e4a0df066d07ab33a78050c98c8aaa23098313fb0015414175f"
TEXT = ("TU TURNO", "TURNO ENEMIGO", "FIN DE LA PARTIDA", "INICIO DE FASE", "FASE SUPERADA")
TOKENS = (
    ("T","U","T","U","R","N","O"),
    ("T","U","R","N","O","E","N","EM","IGO"),
    ("FIN","DE","LA P","A","R","T","I","DA"),
    ("I","N","I","C","I","O","DE","FA","S","E"),
    ("FA","S","E","S","U","P","E","R","A","DA"),
)
COORDS = {"A":(0,0,32,32),"C":(32,0,32,32),"D":(64,0,32,32),"E":(96,0,32,32),"F":(128,0,32,32),"G":(160,0,32,32),"I":(224,0,32,32),"L":(0,32,32,32),"M":(32,32,40,32),"N":(72,32,32,32),"O":(104,32,32,32),"P":(136,32,32,32),"R":(168,32,32,32),"S":(200,32,24,32),"T":(224,32,32,32),"U":(0,64,32,32)}
def require(ok, msg):
    if not ok: raise ValueError(msg)
def pack(fmt, rows):
    return b"".join(struct.pack(fmt,*r) for r in rows)
def unpack_atlas(raw):
    require(len(raw)==12288,"atlas length")
    a=[bytearray(256) for _ in range(96)]
    i=0
    for by in range(0,96,8):
        for bx in range(0,256,32):
            for y in range(by,by+8):
                for x in range(bx,bx+32,2):
                    v=raw[i]; i+=1
                    a[y][x]=v&15; a[y][x+1]=v>>4
    return a
def pack_atlas(a):
    return bytes(a[y][x]|a[y][x+1]<<4 for by in range(0,96,8)
        for bx in range(0,256,32) for y in range(by,by+8)
        for x in range(bx,bx+32,2))
def compose(b):
    require(hashlib.sha256(b).hexdigest()==ORIGINAL,"original block mismatch")
    h=list(struct.unpack_from("<10H",b)); o=list(struct.unpack_from("<10I",b,20))
    def rows(i,fmt): return list(struct.iter_unpack(fmt,b[o[i]:o[i+1]]))
    groups=rows(0,"<4H"); frames=rows(1,"<6H")
    co=rows(2,"<6H"); rect=rows(5,"<8H"); tr=rows(6,"<8h")
    old=unpack_atlas(b[o[8]+60:])
    require(pack_atlas(old)==b[o[8]+60:],"swizzle roundtrip")
    glyph={}
    for c,(x,y,w,z) in COORDS.items():
        lo=min(i for i in range(w) if any(old[j][x+i] for j in range(y,y+z)))
        hi=max(i for i in range(w) if any(old[j][x+i] for j in range(y,y+z)))+1
        glyph[c]=[row[x+lo:x+hi] for row in old[y:y+z]]
    def width(t):
        return sum(10 if c==" " else len(glyph[c][0]) for c in t)+4*sum(a!=" " and z!=" " for a,z in zip(t,t[1:]))
    def align(n):return (n+7)//8*8
    new=[bytearray(256) for _ in range(96)]
    # The two original stripe tiles are preserved at exactly their native coordinates.
    for y in range(64,80):new[y][136:152]=old[y][136:152]
    bins=[(0,0,256),(0,32,256),(0,64,136),(152,64,104)]
    used=[0]*len(bins); loc={}
    for t in sorted(set().union(*map(set,TOKENS)),key=lambda t:(-align(width(t)+2),t)):
        w=align(width(t)+2)
        for i,(bx,y,cap) in enumerate(bins):
            if used[i]+w<=cap:
                x=bx+used[i];used[i]+=w;loc[t]=(x,y,w,32);break
        else: raise ValueError("atlas overflow")
        at=x+1
        for j,c in enumerate(t):
            if c==" ": at+=10;continue
            if j and t[j-1]!=" ": at+=4
            for k,row in enumerate(glyph[c]):new[y+k][at:at+len(row)]=row
            at+=len(glyph[c][0])
        require(at==x+1+width(t),"tile width")
    # Blank tracks retain their keys and use an all-transparent native tile.
    loc[""]=(200,64,8,32)
    require(not any(any(r[200:208]) for r in new[64:96]),"blank tile")
    # Preserve native non-letter IDs; all other slots are reassigned deterministically.
    ids={}; outrect=[rect[0]]+[None]*9+[rect[10],rect[11]]
    for t in sorted(loc):
        x,y,w,z=loc[t]; r=(0,0,x,y,w,z,0,0)
        free=next((i for i,v in enumerate(outrect) if v is None),None)
        if free is None:free=len(outrect);outrect.append(r)
        else:outrect[free]=r
        ids[t]=free
    newco=list(co); newtr=list(tr); ti={v:i for i,v in enumerate(newtr)}
    changed=set()
    for gi,(end,*_) in enumerate(groups):
        start=0 if gi==0 else groups[gi-1][0]+1
        slots=list(range(start+2,end-3))
        j=min(gi,4) if gi!=3 else 3
        if gi>=4:j=4
        text=TEXT[j]; tokens=TOKENS[j]
        pos=[]; cursor=0; at=0
        for t in tokens:
            if cursor and text[cursor]==" ":cursor+=1;at+=10
            elif cursor:at+=4
            require(text[cursor:cursor+len(t)]==t,"text mismatch")
            pos.append((t,at));cursor+=len(t);at+=width(t)
        require(cursor==len(text) and at<=440 and len(pos)<=len(slots),"layout")
        # Each token keeps its native track; trailing unused tracks are transparent.
        layout=pos+[("",0)]*(len(slots)-len(pos))
        for fi,(t,x) in zip(slots,layout):
            a,n,*_=frames[fi]; rs=co[a:a+n]
            require(n>0 and all(r[0] not in (0,10,11) for r in rs),"not a letter track")
            vv=[tr[r[1]] for r in rs]
            w=loc[t][2]; center=round(x-1+w/2-at/2)
            anchor=vv[0][6] if gi==6 else next(v[6] for v in reversed(vv) if v[2]==100)
            for k,(r,v) in enumerate(zip(rs,vv)):
                z=list(v);z[0]=w//2
                if abs(z[6])<1024:z[6]+=center-anchor
                z=tuple(z)
                if z not in ti:ti[z]=len(newtr);newtr.append(z)
                newco[a+k]=(ids[t],ti[z],*r[2:]);changed.add(a+k)
    require(all(newco[i]==r for i,r in enumerate(co) if i not in changed),"nonletter composition changed")
    # Compact exact referenced transforms, without changing any resolved value.
    uniq=[]; ix={}; final=[]
    for r in newco:
        v=newtr[r[1]]
        if v not in ix:ix[v]=len(uniq);uniq.append(v)
        final.append((r[0],ix[v],*r[2:]))
    # Retain all original track/group bytes and 1377 composition records.
    parts=[b[o[0]:o[1]],b[o[1]:o[2]],pack("<6H",final),bytearray(b[o[3]:o[4]]),bytearray(b[o[4]:o[5]]),pack("<8H",outrect),pack("<8h",uniq),b[o[7]:o[8]]]
    oo=[60]
    for part in parts:oo.append(oo[-1]+len(part))
    shift=oo[8]-o[8]
    for i in range(h[4]):
        p=8*i+4;struct.pack_into("<I",parts[3],p,struct.unpack_from("<I",parts[3],p)[0]+shift)
    for i in range(h[5]):
        p=12*i+8;v=struct.unpack_from("<I",parts[4],p)[0]
        if v:struct.pack_into("<I",parts[4],p,v+shift)
    h[6]=len(outrect);h[7]=len(uniq)
    result=struct.pack("<10H",*h)+struct.pack("<10I",*oo,o[9])+b"".join(parts)+b[o[8]:o[8]+60]+pack_atlas(new)
    require((len(result)+4)%16==0,"block alignment")
    require(result[oo[0]:oo[2]]==b[o[0]:o[2]],"track graph altered")
    require(result[oo[8]-4:oo[8]+60]==b[o[8]-4:o[8]+60],"palette changed")
    require(all(final[i][2:]==r[2:] for i,r in enumerate(co)),"timing/flags changed")
    require(all((final[i][0],uniq[final[i][1]])==(r[0],tr[r[1]]) for i,r in enumerate(co) if i not in changed),"nonletter transforms changed")
    return result
