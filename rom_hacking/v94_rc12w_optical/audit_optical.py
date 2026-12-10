#!/usr/bin/env python3
"""RC12W optical kerning audit of the exact RC12U START. No ISO writes.
Input: locally extracted START_JP.LZS from RC12U. Output: 106 native masks,
5329 pair decisions, individual base advances, 389017 triplet checks.
"""
import argparse,collections,csv,hashlib,json,pathlib,string,struct
START="5efdb602d1ef636de24252b6f4f5762321e0fedc577677cace602facc2f44def"
ASCII=string.ascii_letters+string.digits+"!?,.:;-/()[]{}'\""
ACCENT="áéíóúÁÉÍÓÚñÑüÜäàìùāō¡¿«»º—·–"
def require(x,m):
    if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def decode(b):
    require(sha(b)==START,"START RC12U exact")
    n=struct.unpack_from("<I",b,4)[0];m=b[12];o=bytearray();i=16
    while i<len(b):
        c=b[i];i+=1
        if c!=m:o.append(c);continue
        d=b[i];i+=1
        if d==m:o.append(m);continue
        l=b[i];i+=1;d-=d>m
        require(0<l<=d<=len(o),"native non-overlapping LZS")
        o.extend(o[len(o)-d:len(o)-d+l])
    require(len(o)==n,"raw length");return bytes(o)
def members(b):
    n=struct.unpack_from("<I",b)[0];base=16+32*n;p=base;out={}
    for i in range(n):
        at=16+32*i;e=base+struct.unpack_from("<I",b,at)[0]
        name=b[at+4:at+32].split(b"\0")[0].decode()
        require(p<=e<=len(b) and name not in out,"START directory")
        out[name]=b[p:e];p=e
    require(p==len(b),"directory end");return out
def index(c):
    if ord(c)>=128:return 0x23a0+ACCENT.index(c)
    t=0x5c+string.printable.index(c);return 0x2360+t+(t>=0x7f)
def tile(pages,g):
    pg,cell=divmod(g,1296);row,col=divmod(cell,36)
    p=pages[pg];out=[]
    for y in range(14*row,14*row+14):
        for x in range(14*col,14*col+14):
            bx=x//2;off=1040+((y//8)*16+bx//16)*128+(y%8)*16+bx%16
            out.append((p[off]>>(4*(x&1)))&15)
    return bytes(out)
def profile(g,t):
    out=[]
    for y in range(14):
        xs=[x for x in range(14) if g[y*14+x]>=t]
        out.append((min(xs),max(xs)) if xs else None)
    return out
def strict(a,b,ap,bp,ac,bc,base):
    for k in (2,1):
        d=base-k
        if d<2:continue
        g=[(y,d+bp[y][0]-ap[y][1]-1) for y in range(14) if ap[y] and bp[y]]
        if not g or any(v<0 for y,v in g):continue
        z=[y for y,v in g if v==0]
        if len(z)>1 or any(a[y*14+ap[y][1]]>=8 and b[y*14+bp[y][0]]>=8 for y in z):continue
        if any(d+bc[yy][0]-ac[y][1]<2 for y in range(14) if ac[y] for yy in range(max(0,y-1),min(14,y+2)) if bc[yy]):continue
        return k
    return 0
def optical(a,b,ap,bp,ac,bc,base):
    for k in (2,1):
        d=base-k
        if d<2:continue
        if any(l and r and d+r[0]<=l[1] for l,r in zip(ap,bp)):continue
        if any(l and r and d+r[0]-l[1]<2 for l,r in zip(ac,bc)):continue
        if k==2 and strict(a,b,ap,bp,ac,bc,base)!=2:continue
        return k
    return 0
def main():
    p=argparse.ArgumentParser();p.add_argument("start",type=pathlib.Path);p.add_argument("output",type=pathlib.Path);a=p.parse_args()
    require(not a.output.exists(),"new directory required")
    assets=members(decode(a.start.read_bytes()))
    pages=[assets[n] for n in ("FontB0000.txp","FontB0001.txp")]
    for pg in pages:require(pg[16:80]==bytes(v for i in range(16) for v in (255,255,255,17*i)),"native alpha palette")
    chars=list(ASCII+ACCENT);letters=[c for c in chars if c.isalpha()]
    require(len(chars)==106 and len(letters)==73,"character inventory")
    glyphs={};advance={};ids={}
    for c in chars:
        ix=index(c);gid=struct.unpack_from("<H",assets["fontB.fnt"],2*ix)[0]
        metric=struct.unpack_from("<H",assets["fontB.ftd"],2*ix)[0]
        glyphs[c]=tile(pages,gid);advance[c]=15-(metric>>8);ids[c]=gid
        xs=[i%14 for i,v in enumerate(glyphs[c]) if v]
        require(xs and (min(xs),max(xs))==(0,advance[c]-2),"ink geometry "+c)
    ap={c:profile(glyphs[c],1) for c in letters};ac={c:profile(glyphs[c],8) for c in letters}
    decisions={};old={};counts=collections.Counter();oc=collections.Counter()
    packed=bytearray(74*32);mapping=bytearray(512)
    for i,c in enumerate(letters,1):
        if ord(c)<128:mapping[ord(c)]=i
        mapping[256+index(c)-0x2360]=i
        for j,d in enumerate(letters,1):
            args=(glyphs[c],glyphs[d],ap[c],ap[d],ac[c],ac[d],advance[c])
            k=optical(*args);v=strict(*args);x=advance[c]-k
            require(not any(l and r and x+r[0]<=l[1] for l,r in zip(ap[c],ap[d])),"ink overlap")
            require(not any(l and r and x+r[0]-l[1]<2 for l,r in zip(ac[c],ac[d])),"core gap")
            decisions[c,d]=k;old[c,d]=v;counts[k]+=1;oc[v]+=1;packed[i*32+j//4]|=k<<(2*(j%4))
    triples=0
    for c in letters:
        for d in letters:
            x=advance[c]-decisions[c,d]
            for e in letters:
                y=x+advance[d]-decisions[d,e];triples+=1
                require(y>=advance[c]-1 or not any(l and r and y+r[0]<=l[1] for l,r in zip(ap[c],ap[e])),"nonadjacent ink overlap")
    require([counts[k] for k in range(3)]==[1123,3927,279],"expected optical distribution")
    require([oc[k] for k in range(3)]==[3962,1088,279],"expected strict distribution")
    a.output.mkdir();(a.output/"masks").mkdir()
    for c in chars:(a.output/"masks"/f"U{ord(c):04X}.alpha4").write_bytes(glyphs[c])
    with (a.output/"pairs.tsv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f,delimiter="\t");w.writerow(["left","right","base_advance_px","strict_delta_px","optical_delta_px","optical_advance_px"])
        for (c,d),k in decisions.items():w.writerow([c,d,advance[c],-old[c,d],-k,advance[c]-k])
    (a.output/"pair_table.bin").write_bytes(mapping+packed)
    q=dict(version="RC12W optical candidate",start_sha256=START,characters=106,letters=73,pairs=len(decisions),triplets=triples,
           strict_counts=[oc[k] for k in range(3)],optical_counts=[counts[k] for k in range(3)],same_row_ink_overlap=0,nonadjacent_ink_overlap=0,
           word_space_advance=3,table_sha256=sha(mapping+packed),runtime_certified=False,
           glyphs=[dict(character=c,codepoint=ord(c),id=ids[c],advance=advance[c],mask_sha256=sha(glyphs[c])) for c in chars])
    (a.output/"QA.json").write_text(json.dumps(q,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in q.items() if k!="glyphs"},ensure_ascii=False))
if __name__=="__main__":main()
