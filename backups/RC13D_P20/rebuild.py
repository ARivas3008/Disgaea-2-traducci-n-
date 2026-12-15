#!/usr/bin/env python3
"""P20: extend exact P19 ANM 9001; experimental, requires V93-S02 compressor."""
import argparse, hashlib, json, pathlib, struct, subprocess, shutil, gzip
P18A="a6005ff1f441455400d2fbd3ed0b277f0323ebc6851d16d070b9e7aca2a6295a"
P19="1b4082883438c53c23304bc3a4873eb3827783ee413cccfedca4d1f06a808d43"
BLOCK_BEFORE="44b7aadc49050eeb420c0345530a92be25955831285408a14dc85de9c65377fc"
BLOCK_AFTER="de3755ddfcd43705af8252f681def2f4b126720ec47fdf1657a5db47e25b20c3"
START_OFFSET=249824*2048
SIZE_OFFSET=52920
def sha(x):return hashlib.sha256(x).hexdigest()
def file_sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def pack(fmt,rows):return b"".join(struct.pack(fmt,*r) for r in rows)
def blocks(y):
    p=16
    for k in range(struct.unpack_from("<I",y)[0]):
        n=struct.unpack_from("<I",y,p)[0]
        assert n>=64 and p+n<=len(y)
        yield k,p+4,y[p+4:p+n]
        p+=n
    assert p==len(y)
def decode(s):
    size,packed=struct.unpack_from("<II",s,4)
    assert s[:4]==b"dat\0" and packed==len(s)-4
    m=s[12];o=bytearray();i=16
    while i<len(s):
        b=s[i];i+=1
        if b!=m:o.append(b);continue
        d=s[i];i+=1
        if d==m:o.append(m);continue
        n=s[i];i+=1
        if d>m:d-=1
        assert 0<d<=len(o) and n>0
        o.extend((o[-d:]*((n+d-1)//d))[:n])
        assert len(o)<=size
    assert len(o)==size
    return bytes(o)
def inner(b):
    n=struct.unpack_from("<I",b)[0];h=16+32*n;p=h;o={}
    for i in range(n):
        t=16+i*32;e=h+struct.unpack_from("<I",b,t)[0];name=b[t+4:t+32].split(b"\0")[0].decode("ascii")
        assert p<=e<=len(b) and name not in o
        o[name]=b[p:e];p=e
    assert p==len(b)
    return o
def compose(b):
    assert sha(b)==BLOCK_BEFORE
    h=struct.unpack_from("<10H",b);o=struct.unpack_from("<10I",b,20)
    secs={i:list(struct.iter_unpack(fmt,b[o[i]:o[i+1]])) for i,fmt in [(0,"<4H"),(1,"<6H"),(2,"<6H"),(5,"<8H"),(6,"<8h")]}
    letters={1:"P",2:"L",3:"A",4:"Y",5:"E",6:"R",7:"T",8:"U",9:"N",12:"M",13:"G",14:"O",15:"V",16:"S",17:"C",18:"D",19:"F",20:"I"}
    glyph={v:k for k,v in letters.items()}
    bounds={"A":(7,29),"D":(6,26),"E":(7,26),"F":(7,25),"I":(13,22),"L":(8,25),"N":(4,27),"P":(7,25),"R":(7,28),"S":(5,22),"T":(5,26),"U":(5,28)}
    rects=secs[5]
    texts={2:"FIN DE LA PARTIDA",4:"FASE SUPERADA",5:"FASE SUPERADA",6:"FASE SUPERADA"}
    def layout(text):
        parts=[];at=0
        for ch in text:
            if ch==" ":at+=10;continue
            nr=glyph[ch];w=rects[nr][4];lo,hi=bounds[ch]
            parts.append((nr,at-lo+w//2,w));at+=hi-lo+4
        span=at-3
        assert span<=440
        return [(nr,round(x-span/2),w) for nr,x,w in parts],span
    trans=list(secs[6]);comp=[];frames=[];groups=[];plans=[]
    for g,(end,*rest) in enumerate(secs[0]):
        first=0 if g==0 else secs[0][g-1][0]+1
        oldframes=list(range(first,end+1))
        if g in texts:
            slots=oldframes[2:-4]
            assert "".join(letters[secs[2][secs[1][j][0]][0]] for j in slots)==("GAMEOVER" if g==2 else "STAGECLEAR")
            lay,span=layout(texts[g])
            # Map additional letters across original timing slots; keep first and last.
            plan=[(j,None) for j in oldframes[:2]]+[(slots[round(i*(len(slots)-1)/(len(lay)-1))],spec) for i,spec in enumerate(lay)]+[(j,None) for j in oldframes[-4:]]
        else:
            plan=[(j,None) for j in oldframes]
        start=len(frames);mapping={}
        for j,spec in plan:
            mapping.setdefault(j,len(frames));frames.append(None)
        plans.append((g,start,plan,mapping))
        groups.append([len(frames)-1,rest[0],rest[1],len(frames) if g<6 else rest[2]])
    for g,start,plan,mapping in plans:
        for i,(j,spec) in enumerate(plan):
            a,n,c,d,e,fl=secs[1][j]
            rs=secs[2][a:a+n] if n else []
            if spec:
                nr,x,w=spec;ts=[secs[6][r[1]] for r in rs];rr=[]
                # Match P19's experimental entry policy for the three animated groups.
                # Continuation retains the original scale/timing and vertical movement,
                # and moves normal horizontal keys relative to the entry anchor.
                firstpos=next(k for k,t in enumerate(ts) if t[2]==100)
                anchor=ts[max(0,firstpos-4)][6] if g!=6 else ts[0][6]
                for k,r in enumerate(rs):
                    t=list(ts[k]);t[0]=w//2
                    if g==6:
                        if abs(t[6])<1024:t[6]=x+t[6]-anchor
                    else:
                        t[6]=x+(max(-220,min(220,t[6]-anchor)) if k<firstpos and t[2]==-100 else 0)
                        t[7]=0
                    ti=len(trans);trans.append(tuple(t));rr.append((nr,ti,*r[2:]))
                rs=rr
            aa=len(comp) if n else 65535;comp.extend(rs)
            if g in texts:
                c=start+2 if i==1 else (mapping[c] if c!=65535 else 65535)
                d=start+i+1 if d!=65535 else 65535
            else:
                c=mapping[c] if c!=65535 else 65535;d=mapping[d] if d!=65535 else 65535
            frames[start+i]=(aa,n,c,d,e,fl)
    # Pad with unreferenced composition entries to preserve block alignment.
    def pieces():
        return [pack("<4H",groups),pack("<6H",frames),pack("<6H",comp),bytearray(b[o[3]:o[4]]),bytearray(b[o[4]:o[5]]),pack("<8H",rects),pack("<8h",trans),b[o[7]:o[8]]]
    for _ in range(4):
        if (64+sum(map(len,pieces()))+len(b[o[8]:]))%16==0:break
        comp.append(secs[2][0])
    pp=pieces();oo=[60]
    for part in pp:oo.append(oo[-1]+len(part))
    shift=oo[8]-o[8]
    for i in range(h[4]):
        e=struct.unpack_from("<I",pp[3],8*i+4)[0];struct.pack_into("<I",pp[3],8*i+4,e+shift)
    for i in range(h[5]):
        e=struct.unpack_from("<I",pp[4],12*i+8)[0]
        if e:struct.pack_into("<I",pp[4],12*i+8,e+shift)
    hh=list(h);hh[2]=len(frames);hh[3]=len(comp);hh[7]=len(trans)
    nb=struct.pack("<10H",*hh)+struct.pack("<10I",*oo,o[9])+b"".join(pp)+b[o[8]:]
    assert (len(nb)+4)%16==0
    assert nb[oo[8]-4:]==b[o[8]-4:]
    assert all(x[0]<len(rects) and x[1]<len(trans) for x in comp)
    assert all((x[0]==65535 or x[0]+x[1]<=len(comp)) and (x[2]==65535 or x[2]<len(frames)) and (x[3]==65535 or x[3]<len(frames)) for x in frames)
    for g,start,plan,mapping in plans:
        for i,(j,spec) in enumerate(plan):
            a,n,*_=secs[1][j];aa,nn,*_=frames[start+i]
            assert n==nn
            if not spec and n:assert secs[2][a:a+n]==comp[aa:aa+n]
            if spec:
                assert all(r[0]==spec[0] for r in comp[aa:aa+n])
                assert [r[2:] for r in secs[2][a:a+n]]==[r[2:] for r in comp[aa:aa+n]]
    assert sha(nb)=="de3755ddfcd43705af8252f681def2f4b126720ec47fdf1657a5db47e25b20c3"
    return nb
def replace_start(s,compressor):
    old=decode(s);members=inner(old);y=members["anm0000.dat"]
    found=[(j,off,b) for j,off,b in blocks(y) if struct.unpack_from("<H",b)[0]==9001]
    assert len(found)==1
    j,off,b=found[0];nb=compose(b)
    newy=y[:off-4]+struct.pack("<I",len(nb)+4)+nb+y[off+len(b):]
    assert all(x[2]==z[2] for x,z in zip(blocks(y),blocks(newy)) if x[0]!=j)
    count=struct.unpack_from("<I",old)[0];hs=16+32*count;p=hs;out=bytearray(old[:hs])
    for i in range(count):
        t=16+32*i;e=hs+struct.unpack_from("<I",old,t)[0];name=old[t+4:t+32].split(b"\0")[0]
        out.extend(newy if name==b"anm0000.dat" else old[p:e]);struct.pack_into("<I",out,t,len(out)-hs);p=e
    assert p==len(old)
    res=subprocess.run([str(compressor.resolve()),str(s[12])],input=out,stdout=subprocess.PIPE,check=True)
    packed=bytearray(s[:16])+res.stdout;struct.pack_into("<II",packed,4,len(out),len(packed)-4)
    assert decode(packed)==out
    mm=inner(out);assert all(members[k]==mm[k] for k in members if k!="anm0000.dat")
    return bytes(packed)
def patch_edat(ed,compressor):
    assert ed[:8]==b"NISPACK\0"
    for i in range(struct.unpack_from("<I",ed,12)[0]):
        t=16+44*i
        if ed[t:t+32].split(b"\0")[0]==b"start_jp.lzs":
            a,n=struct.unpack_from("<II",ed,t+32);assert a+n==len(ed)
            ss=replace_start(ed[a:],compressor);out=bytearray(ed[:a])+ss
            struct.pack_into("<I",out,t+36,len(ss));return bytes(out)
    raise ValueError("START missing")

P20="fc7d6eca345e6932ad6ff3f3172977c04994186cf67f476908156849a486a824"
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("p19","output","compressor"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args()
    assert not a.output.exists() and file_sha(a.p19)==P19
    with a.p19.open("rb") as f:
        f.seek(START_OFFSET);s=f.read(4957703)
        f.seek(SIZE_OFFSET);assert f.read(8)==struct.pack("<I",len(s))+struct.pack(">I",len(s))
    assert sha(s)=="917fcd96a667c88aab1e3f4227ac85c78ed5a568547ae059f5c1e2fe94d6399e"
    ns=replace_start(s,a.compressor)
    assert len(ns)==4963019 and sha(ns)=="2e4a8ba4f50a606e3c1d17c5951a56f115c9c28c0696791fda31a27ce50f653d"
    tmp=a.output.with_name(a.output.name+".partial");assert not tmp.exists()
    try:
        shutil.copyfile(a.p19,tmp)
        with tmp.open("r+b") as f:
            f.seek(START_OFFSET);f.write(ns)
            f.seek(SIZE_OFFSET);f.write(struct.pack("<I",len(ns))+struct.pack(">I",len(ns)))
        assert file_sha(tmp)==P20
        tmp.rename(a.output)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    print(P20)
if __name__=="__main__":main()
