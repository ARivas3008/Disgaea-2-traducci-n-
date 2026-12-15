#!/usr/bin/env python3
"""P19: native ANM 9001 composition. Requires exact P18A ISO, historical P14 DLC and V93-S02 compressor."""
import argparse, hashlib, json, pathlib, struct, subprocess, shutil, gzip
P18A="a6005ff1f441455400d2fbd3ed0b277f0323ebc6851d16d070b9e7aca2a6295a"
P19="1b4082883438c53c23304bc3a4873eb3827783ee413cccfedca4d1f06a808d43"
BLOCK_BEFORE="9e15e7d942d64e4a0df066d07ab33a78050c98c8aaa23098313fb0015414175f"
BLOCK_AFTER="44b7aadc49050eeb420c0345530a92be25955831285408a14dc85de9c65377fc"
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
    letters={1:"P",2:"L",3:"A",4:"Y",5:"E",6:"R",7:"T",8:"U",9:"N",12:"M",13:"G",14:"O",15:"V",16:"S",17:"C"}
    coords={"A":(0,0,32,32),"C":(32,0,32,32),"D":(64,0,32,32),"E":(96,0,32,32),"F":(128,0,32,32),"G":(160,0,32,32),"H":(192,0,32,32),"I":(224,0,32,32),"L":(0,32,32,32),"M":(32,32,40,32),"N":(72,32,32,32),"O":(104,32,32,32),"P":(136,32,32,32),"R":(168,32,32,32),"S":(200,32,24,32),"T":(224,32,32,32),"U":(0,64,32,32),"V":(32,64,32,32),"W":(64,64,40,32),"Y":(104,64,32,32)}
    bounds={"A":(7,29),"C":(8,25),"D":(6,26),"E":(7,26),"F":(7,25),"G":(7,26),"H":(8,30),"I":(13,22),"L":(8,25),"M":(6,34),"N":(4,27),"O":(7,26),"P":(7,25),"R":(7,28),"S":(5,22),"T":(5,26),"U":(5,28),"V":(3,27),"W":(2,38),"Y":(4,27)}
    rects=list(secs[5]);glyph={ch:i for i,ch in letters.items()}
    for c in "DFI":
        x,y,w,hh=coords[c];glyph[c]=len(rects);rects.append((0,0,x,y,w,hh,0,0))
    texts={0:"TU TURNO",1:"TURNO ENEMIGO",3:"INICIO DE FASE"}
    def layout(text):
        parts=[];at=0
        for ch in text:
            if ch==" ":at+=10;continue
            x,y,w,hh=coords[ch];lo,hi=bounds[ch];parts.append((ch,at-lo+w//2,w));at+=hi-lo+1+3
        span=at-3
        return [(ch,round(x-span/2),w) for ch,x,w in parts],span
    trans=list(secs[6]);comp=[];newframes=[];newgroups=[];group_info=[]
    for g,(end,*rest) in enumerate(secs[0]):
        first=0 if g==0 else secs[0][g-1][0]+1;oldframes=list(range(first,end+1))
        if g in texts:
            slots=oldframes[2:-4];assert all(secs[2][secs[1][j][0]][0] in letters for j in slots)
            lay,span=layout(texts[g])
            plan=[(j,None) for j in oldframes[:2]]+[(slots[min(i,len(slots)-1)],(ch,x,w,i)) for i,(ch,x,w) in enumerate(lay)]+[(j,None) for j in oldframes[-4:]]
        else:
            plan=[(j,None) for j in oldframes];span=0
        startnew=len(newframes);localmap={}
        for j,spec in plan:
            localmap.setdefault(j,len(newframes));newframes.append(None)
        group_info.append((g,first,end,startnew,plan,localmap,span))
        newgroups.append([len(newframes)-1,rest[0],rest[1],len(newframes) if g<6 else rest[2]])
    for g,first,end,startnew,plan,localmap,span in group_info:
        for i,(j,spec) in enumerate(plan):
            a,n,c,d,e,fl=secs[1][j];rlist=secs[2][a:a+n] if n else []
            if spec:
                ch,x,w,slot=spec;nr=glyph[ch];src_tr=[secs[6][r[1]] for r in rlist]
                firstpos=next(k for k,t in enumerate(src_tr) if t[2]==100)
                plateau=src_tr[max(0,firstpos-4)][6];rr=[]
                for k,r in enumerate(rlist):
                    t=list(src_tr[k]);t[0]=w//2
                    t[6]=x+(max(-220,min(220,t[6]-plateau)) if k<firstpos and t[2]==-100 else 0);t[7]=0
                    ti=len(trans);trans.append(tuple(t));rr.append((nr,ti,*r[2:]))
                rlist=rr
            aa=len(comp) if n else 65535;comp.extend(rlist)
            if g in texts:
                c=startnew+2 if i==1 else (localmap[c] if c!=65535 else 65535)
                d=startnew+i+1 if d!=65535 else 65535
            else:
                c=localmap[c] if c!=65535 else 65535;d=localmap[d] if d!=65535 else 65535
            newframes[startnew+i]=(aa,n,c,d,e,fl)
    # Two unused neutral composition records maintain native 16-byte block alignment.
    comp.extend([secs[2][0]]*2)
    pieces=[pack("<4H",newgroups),pack("<6H",newframes),pack("<6H",comp),bytearray(b[o[3]:o[4]]),bytearray(b[o[4]:o[5]]),pack("<8H",rects),pack("<8h",trans),b[o[7]:o[8]]]
    new_o=[60]
    for part in pieces:new_o.append(new_o[-1]+len(part))
    shift=new_o[8]-o[8]
    for i in range(h[4]):
        e=struct.unpack_from("<I",pieces[3],8*i+4)[0];struct.pack_into("<I",pieces[3],8*i+4,e+shift)
    for i in range(h[5]):
        e=struct.unpack_from("<I",pieces[4],12*i+8)[0]
        if e:struct.pack_into("<I",pieces[4],12*i+8,e+shift)
    new_h=list(h);new_h[2]=len(newframes);new_h[3]=len(comp);new_h[6]=len(rects);new_h[7]=len(trans)
    nb=struct.pack("<10H",*new_h)+struct.pack("<10I",*new_o,o[9])+b"".join(pieces)+b[o[8]:]
    assert (len(nb)+4)%16==0 and sha(nb)==BLOCK_AFTER
    assert nb[new_o[8]-4:]==b[o[8]-4:]
    assert all(x[0]<len(rects) and x[1]<len(trans) for x in comp)
    assert all((x[0]==65535 or x[0]+x[1]<=len(comp)) and (x[2]==65535 or x[2]<len(newframes)) and (x[3]==65535 or x[3]<len(newframes)) for x in newframes)
    for g,first,end,startnew,plan,localmap,span in group_info:
        if g not in texts:
            for i,(j,_) in enumerate(plan):
                a,n,*_=secs[1][j];aa,nn,*_=newframes[startnew+i]
                assert n==nn and (not n or secs[2][a:a+n]==comp[aa:aa+n])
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
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("p18a",type=pathlib.Path);p.add_argument("output",type=pathlib.Path);p.add_argument("compressor",type=pathlib.Path)
    a=p.parse_args();assert not a.output.exists() and file_sha(a.p18a)==P18A
    with a.p18a.open("rb") as f:
        f.seek(START_OFFSET);s=f.read(4954563)
        f.seek(SIZE_OFFSET);assert f.read(8)==struct.pack("<I",len(s))+struct.pack(">I",len(s))
    assert sha(s)=="78a09e4e19d4855f149617a9dc32f6e3854d881067e24277a7d7b5b2a80b6c43"
    ns=replace_start(s,a.compressor)
    assert len(ns)==4957703 and sha(ns)=="917fcd96a667c88aab1e3f4227ac85c78ed5a568547ae059f5c1e2fe94d6399e"
    temp=a.output.with_name(a.output.name+".partial");assert not temp.exists()
    try:
        shutil.copyfile(a.p18a,temp)
        with temp.open("r+b") as f:
            f.seek(START_OFFSET);f.write(ns)
            f.seek(SIZE_OFFSET);f.write(struct.pack("<I",len(ns))+struct.pack(">I",len(ns)))
        assert file_sha(temp)==P19
        temp.rename(a.output)
    except BaseException:
        temp.unlink(missing_ok=True);raise
    print(P19)
if __name__=="__main__":main()
