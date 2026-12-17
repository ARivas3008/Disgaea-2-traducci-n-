#!/usr/bin/env python3
"""A08N: center terminal visible keys of the special victory group.
Exact A08M ANM 9001 input; only its group 6 letter transforms are changed.
"""
import argparse, collections, hashlib, pathlib, struct
BEFORE="6b195ab235c61ac3af8fed8e9a950fc9f78f8d6a5fb96ced7c23696eed875dbf"
AFTER="d505de479f4a1beca3de7dc3b4b1b9924451052b89afe4ca9ce7fc72397f6fe2"
def sha(b):return hashlib.sha256(b).hexdigest()
def compose(m):
    assert sha(m)==BEFORE
    o=struct.unpack_from("<10I",m,20)
    def rows(i,f):return list(struct.iter_unpack(f,m[o[i]:o[i+1]]))
    g,f,c,t=[rows(i,fmt) for i,fmt in ((0,"<4H"),(1,"<6H"),(2,"<6H"),(6,"<8h"))]
    slots=list(range(g[5][0]+3,g[6][0]-3))
    ref=list(range(g[4][0]+3,g[5][0]-3))
    assert len(slots)==len(ref)==12
    changed={k for j in slots for k in range(f[j][0],f[j][0]+f[j][1])}
    requests=collections.defaultdict(list)
    for j,rj in zip(slots,ref):
        a,n,*_=f[j];ra,rn,*_=f[rj]
        target=t[c[ra+rn-1][1]][6]
        valid=[t[r[1]][6] for r in c[a:a+n] if abs(t[r[1]][6])<1024]
        anchor=valid[-1]
        for k in range(a,a+n):
            v=t[c[k][1]]
            if abs(v[6])>=1024:continue
            q=list(v);q[6]+=target-anchor
            requests[tuple(q)].append(k)
    protected={r[1] for k,r in enumerate(c) if k not in changed or abs(t[r[1]][6])>=1024}
    free=iter(i for i in range(len(t)) if i not in protected)
    nt=list(t);nc=list(c);idx={t[i]:i for i in protected}
    for q,ks in requests.items():
        if q not in idx:
            i=next(free);idx[q]=i;nt[i]=q
        for k in ks:
            r=c[k];nc[k]=(r[0],idx[q],*r[2:])
    out=bytearray(m)
    out[o[2]:o[3]]=b"".join(struct.pack("<6H",*r) for r in nc)
    out[o[6]:o[7]]=b"".join(struct.pack("<8h",*r) for r in nt)
    assert len(out)==len(m)
    assert all(nc[k]==r and nt[r[1]]==t[r[1]] for k,r in enumerate(c) if k not in changed)
    assert all(nc[k][0]==r[0] and nc[k][2:]==r[2:] and nt[nc[k][1]][:6]==t[r[1]][:6] and nt[nc[k][1]][7]==t[r[1]][7] for k,r in enumerate(c))
    assert all(nt[nc[k][1]]==t[c[k][1]] for k in changed if abs(t[c[k][1]][6])>=1024)
    assert sha(out)==AFTER
    return bytes(out)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    with a.output.open("xb") as f:f.write(compose(a.input.read_bytes()))
