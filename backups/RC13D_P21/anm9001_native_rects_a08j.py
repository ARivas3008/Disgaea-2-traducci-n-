#!/usr/bin/env python3
"""A08J experimental: preserve every native rectangle and split each banner across native-sized tiles."""
import hashlib, struct
def compose(original, unpack, pack_atlas, coords):
    assert hashlib.sha256(original).hexdigest()=="9e15e7d942d64e4a0df066d07ab33a78050c98c8aaa23098313fb0015414175f"
    h=struct.unpack_from("<10H",original);o=struct.unpack_from("<10I",original,20)
    assert h==(9001,7,109,1377,1,1,18,293,2,0)
    def rows(i,f):return list(struct.iter_unpack(f,original[o[i]:o[i+1]]))
    groups=rows(0,"<4H");frames=rows(1,"<6H");comps=rows(2,"<6H")
    rects=rows(5,"<8H");trans=rows(6,"<8h")
    atlas=unpack(original[o[8]+60:])
    glyph={}
    for c,(x,y,w,z) in coords.items():
        lo=min(i for i in range(w) if any(atlas[j][x+i] for j in range(y,y+z)))
        hi=max(i for i in range(w) if any(atlas[j][x+i] for j in range(y,y+z)))+1
        glyph[c]=[bytes(row[x+lo:x+hi]) for row in atlas[y:y+z]]
    phrases=("TU TURNO","TURNO ENEMIGO","FIN DE LA PARTIDA","INICIO DE FASE","FASE SUPERADA")
    tilegroups=((1,2),(3,4,5),(6,7,12),(8,9,13),(14,15,17))
    scales=(250,275,250,275,275)
    selectors=((5,6),(19,21,22),(35,36,37),(49,50,51),(65,66,67),(81,82,83),(97,98,99))
    blank=16
    newatlas=[bytearray(row) for row in atlas]
    for i in (*[j for t in tilegroups for j in t],blank):
        _,_,x,y,w,z,_,_=rects[i]
        for j in range(y,y+z):newatlas[j][x:x+w]=bytes(w)
    sizes=[]
    for phrase,tiles,scale in zip(phrases,tilegroups,scales):
        raster=[bytearray() for _ in range(32)]
        for i,c in enumerate(phrase):
            for y,row in enumerate(raster):
                if c==" ":row.extend(bytes(9))
                else:
                    if i and phrase[i-1]!=" ":row.extend(bytes(3))
                    row.extend(glyph[c][y])
        widths=[rects[t][4] for t in tiles];total=sum(widths)
        original_width=len(raster[0])
        # Max-pool over each pixel interval, choosing the sample nearest its center
        # if possible, otherwise the nearest nonzero palette index. No new colors.
        def sample(row,i):
            lo=i*original_width//total
            hi=max(lo+1,(i+1)*original_width//total)
            mid=min(hi-1,(lo+hi)//2)
            if row[mid]:return row[mid]
            return next((row[k] for k in sorted(range(lo,hi),key=lambda k:abs(k-mid)) if row[k]),0)
        reduced=[bytes(sample(row,i) for i in range(total)) for row in raster]
        at=0; centers=[]
        for t,w in zip(tiles,widths):
            _,_,x,y,_,z,_,_=rects[t]
            assert z==32
            for j in range(z):newatlas[y+j][x:x+w]=reduced[j][at:at+w]
            centers.append(round((at+w/2-total/2)*scale/100));at+=w
        sizes.append((centers,total*scale//100))
    letters={k for i,(end,*_) in enumerate(groups) for f in range((0 if i==0 else groups[i-1][0]+1)+2,end-3) for k in range(frames[f][0],frames[f][0]+frames[f][1])}
    protected={r[1] for k,r in enumerate(comps) if k not in letters}
    free=[i for i in range(len(trans)) if i not in protected]
    newco=list(comps);newtr=list(trans);assigned={}
    for k in letters:newco[k]=(blank,*comps[k][1:])
    for gi,selected in enumerate(selectors):
        pi=min(gi,4);tiles=tilegroups[pi];scale=scales[pi];centers,_=sizes[pi]
        for f,tile,center in zip(selected,tiles,centers):
            a,n,*_=frames[f]
            old_anchor=trans[comps[a+n-1][1]][6]
            w=rects[tile][4]
            for k in range(a,a+n):
                r=comps[k];v=trans[r[1]]
                q=list(v);q[0]=w//2;q[1]=16
                q[2]=round(abs(v[2])*scale/100)
                q[6]=v[6]-old_anchor+center
                assert -480<=q[6]<=480 and 0<=q[2]<=300
                q=tuple(q)
                if q not in assigned:
                    assert len(assigned)<len(free)
                    assigned[q]=free[len(assigned)];newtr[assigned[q]]=q
                newco[k]=(tile,assigned[q],*r[2:])
    out=bytearray(original)
    out[o[2]:o[3]]=b"".join(struct.pack("<6H",*r) for r in newco)
    out[o[6]:o[7]]=b"".join(struct.pack("<8h",*r) for r in newtr)
    out[o[8]+60:]=pack_atlas(newatlas)
    assert len(out)==len(original)
    assert out[:o[2]]==original[:o[2]]
    assert out[o[3]:o[6]]==original[o[3]:o[6]]
    assert out[o[7]:o[8]+60]==original[o[7]:o[8]+60]
    assert all(r[2:]==newco[k][2:] for k,r in enumerate(comps))
    assert all(newco[k]==r and newtr[r[1]]==trans[r[1]] for k,r in enumerate(comps) if k not in letters)
    assert all(not any(newatlas[y][rects[blank][2]:rects[blank][2]+rects[blank][4]]) for y in range(rects[blank][3],rects[blank][3]+rects[blank][5]))
    assert all(any(any(row[rects[t][2]:rects[t][2]+rects[t][4]]) for row in newatlas[rects[t][3]:rects[t][3]+rects[t][5]]) for tiles in tilegroups for t in tiles)
    return bytes(out), {"unique_transforms":len(assigned),"widths":[x[1] for x in sizes],"protected_transforms":len(protected)}
