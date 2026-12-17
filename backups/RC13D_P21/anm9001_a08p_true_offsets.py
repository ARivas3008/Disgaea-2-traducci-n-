#!/usr/bin/env python3
"""A08P: true ANM offsets relative to four-byte length prefix."""
import struct,hashlib
PHRASES=('TU TURNO','TURNO ENEMIGO','FIN DE LA PARTIDA','INICIO DE FASE','FASE SUPERADA')
JP='9e15e7d942d64e4a0df066d07ab33a78050c98c8aaa23098313fb0015414175f'
def sha(b):return hashlib.sha256(b).hexdigest()
def pack(fmt,rows):return b''.join(struct.pack(fmt,*r) for r in rows)
def parse(b):
    h=struct.unpack_from('<10H',b);o=struct.unpack_from('<9I',b,20)
    assert o[0]==60 and all(a<=z for a,z in zip(o,o[1:]))
    def rows(i,fmt):return list(struct.iter_unpack(fmt,b[o[i]-4:o[i+1]-4]))
    g,f,c,r,t=[rows(i,fmt) for i,fmt in ((0,'<4H'),(1,'<6H'),(2,'<6H'),(5,'<8H'),(6,'<8h'))]
    assert tuple(map(len,(g,f,c,r,t)))==(h[1],h[2],h[3],h[6],h[7])
    return h,o,g,f,c,r,t
def compose(b):
    assert sha(b)==JP
    h,o,g,f,c,r,t=parse(b);h=list(h)
    assert struct.unpack_from('<II',b,o[3]-4)==(o[8],16)
    assert struct.unpack_from('<I',b,o[4]-4)[0]==o[8]+64
    palette=b[o[8]-4:o[8]+60];raw=b[o[8]+60:];assert len(raw)==12288 and len(palette)==64
    atlas=[bytearray(256) for _ in range(96)];i=0
    for by in range(0,96,8):
        for bx in range(0,256,32):
            for y in range(by,by+8):
                for x in range(bx,bx+32,2):
                    v=raw[i];i+=1;atlas[y][x]=v&15;atlas[y][x+1]=v>>4
    ids={'P':1,'L':2,'A':3,'E':5,'R':6,'T':7,'U':8,'N':9,'M':12,'G':13,'O':14,'S':16,'C':17}
    for ch,slot,x in (('D',4,64),('F',15,128),('I',18,224)):
        rect=(0,0,0,0,x,0,32,32)
        if slot==len(r):r.append(rect)
        else:r[slot]=rect
        ids[ch]=slot
    def ink(ch):
        _,_,_,_,x,y,w,z=r[ids[ch]]
        on=[i for i in range(w) if any(palette[atlas[j][x+i]*4+3] for j in range(y,y+z))]
        assert on;return on[0],on[-1]+1,w
    def layout(text):
        positions=[];x=0
        for ch in text:
            if ch==' ':x+=10;continue
            lo,hi,w=ink(ch);positions.append((ch,x-lo+w//2,w,lo,hi));x+=hi-lo+3
        span=x-3;return [(ch,round(x-span/2),w,lo,hi) for ch,x,w,lo,hi in positions],span
    ng=[];nf=[];nc=[];nt=[];index={};audit=[]
    def tid(tr):
        if tr not in index:index[tr]=len(nt);nt.append(tr)
        return index[tr]
    for gi,(gid,start,end,gflags) in enumerate(g):
        assert gid==gi;slots=list(range(start+2,end-3));lay,width=layout(PHRASES[min(gi,4)])
        plan=[(j,None) for j in range(start,start+2)]
        plan += [(slots[round(i*(len(slots)-1)/max(1,len(lay)-1))],spec) for i,spec in enumerate(lay)]
        plan += [(j,None) for j in range(end-3,end+1)]
        first=len(nf);mapping={}
        for i,(j,spec) in enumerate(plan):mapping.setdefault(j,first+i)
        ng.append((gid,first,first+len(plan)-1,gflags));final=[]
        for i,(j,spec) in enumerate(plan):
            a,fl,at,n,child,nxt=f[j];keys=c[at:at+n] if n else []
            if spec:
                ch,x,w,lo,hi=spec;src=[t[k[3]] for k in keys];anchor=src[-1][0]
                assert all(k[2]==keys[0][2] for k in keys)
                newkeys=[]
                for k,v in zip(keys,src):
                    q=list(v);q[2]=w//2
                    if gi<6:q[0]=round(255+(v[0]-255)*(x-255)/(anchor-255))
                    else:q[0]=v[0]+x-anchor
                    newkeys.append((k[0],k[1],ids[ch],tid(tuple(q)),k[4],k[5]))
                    assert q[1]==v[1] and q[3:]==list(v[3:])
                assert nt[newkeys[-1][3]][0]==x
                assert [k[:2]+k[4:] for k in keys]==[k[:2]+k[4:] for k in newkeys]
                keys=newkeys;final.append((x-w//2+lo,x-w//2+hi))
            else:
                keys=[(k[0],k[1],k[2],tid(t[k[3]]),k[4],k[5]) for k in keys]
                assert [(k[:3],nt[k[3]],k[4:]) for k in keys]==[(k[:3],t[k[3]],k[4:]) for k in c[at:at+n]]
            aa=len(nc) if n else at;nc.extend(keys)
            if i==1:child=first+2
            elif child!=65535:child=mapping[child]
            if nxt!=65535:nxt=first+i+1
            nf.append((a,fl,aa,n,child,nxt))
        audit.append((gi,PHRASES[min(gi,4)],len(lay),width,min(a for a,b in final),max(b for a,b in final)))
        assert abs(audit[-1][-2]+audit[-1][-1])<=1
    sec3=bytearray(b[o[3]-4:o[4]-4]);sec4=bytearray(b[o[4]-4:o[5]-4]);colors=b[o[7]-4:o[8]-4]
    def sections():return [pack('<4H',ng),pack('<6H',nf),pack('<6H',nc),sec3,sec4,pack('<8H',r),pack('<8h',nt),colors]
    for _ in range(4):
        if (60+sum(map(len,sections()))+len(palette)+len(raw))%16==0:break
        nc.append(nc[0])
    pp=sections();oo=[60]
    for p in pp:oo.append(oo[-1]+len(p))
    struct.pack_into('<I',sec3,0,oo[8]);struct.pack_into('<I',sec4,0,oo[8]+64)
    h[2:4]=len(nf),len(nc);h[6:8]=len(r),len(nt)
    out=struct.pack('<10H9I',*h,*oo)+b''.join(pp)+palette+raw
    assert (len(out)+4)%16==0
    hh,off,gg,ff,cc,rr,tt=parse(out)
    assert out[off[7]-4:off[8]-4]==colors
    assert out[off[8]-4:]==palette+raw
    assert struct.unpack_from('<II',out,off[3]-4)==(off[8],16)
    assert struct.unpack_from('<I',out,off[4]-4)[0]==off[8]+64
    assert all(k[2]<len(rr) and k[3]<len(tt) for k in cc)
    for gid,first,end,flags in gg:
        j=ff[first+1][4];chain=[]
        while j!=65535:
            assert first+2<=j<end and j not in chain;chain.append(j);j=ff[j][5]
        assert len(chain)==audit[gid][2]+3
        assert [cc[ff[j][2]][2] for j in chain[:-3]]==[ids[ch] for ch in PHRASES[min(gid,4)].replace(' ','')]
        for j in range(first,end+1):
            at,n=ff[j][2:4];assert not n or at+n<=len(cc)
    assert sha(out)=='4c0476edd06ad0ca9ac1d05d9cfca5b47ba90f02ecc7b85c9ee15bcb2fedb5ad'
    return out,audit
if __name__=='__main__':
    import sys,pathlib
    b,a=compose(pathlib.Path(sys.argv[1]).read_bytes())
    with pathlib.Path(sys.argv[2]).open('xb') as f:f.write(b)
    print(sha(b),len(b),a)
