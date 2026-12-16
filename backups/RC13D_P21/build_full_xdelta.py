#!/usr/bin/env python3
"""Compose FULL D2DP1 layers into a single RFC 3284 VCDIFF patch.
Only source-relative COPY and ADD, no secondary compression. No game ISO output.
"""
import argparse, gzip, hashlib, io, json, mmap, pathlib, struct, zipfile
LIMIT=4194304
ARCHIVE="73f0150a2e5713d71bff8cd63bc9bf26ddb16a78b74ef2960a57f85c0edbb25a"
JP="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
TARGET="99abd476ddccaba71653aa4899b22000f4ef2c3e24d661acd6a6ed4edee0e790"
def req(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def plen(p):return len(p) if isinstance(p,bytes) else p[1]
def cut(p,start,n):
    req(0<=start<=plen(p) and 0<=n<=plen(p)-start,"slice")
    return p[start:start+n] if isinstance(p,bytes) else (p[0]+start,n)
def sliceops(seq,start,n):
    req(start>=0 and n>=0,"negative slice")
    end=start+n;at=0;out=[]
    for q in seq:
        e=at+plen(q)
        if e>start and at<end:
            lo=max(at,start);hi=min(e,end);out.append(cut(q,lo-at,hi-lo))
        at=e
        if at>=end:break
    req(sum(map(plen,out))==n,"slice outside source")
    return out
def parse(d):
    req(d[:6]==b"D2DP1\0","D2DP1 header");i=6;out=[]
    while i<len(d):
        op=d[i];i+=1
        if op==0:
            req(i==len(d),"trailing bytes");return out
        if op==1:
            off,n=struct.unpack_from("<QI",d,i);i+=12
            req(n>0,"empty copy");out.append((off,n))
        elif op==2:
            n=struct.unpack_from("<I",d,i)[0];i+=4
            req(0<n<=len(d)-i,"truncated literal");out.append(d[i:i+n]);i+=n
        else:raise ValueError("unknown D2DP1 opcode")
    raise ValueError("missing terminator")
def evalops(seq,source):
    out=bytearray()
    for p in seq:
        if isinstance(p,bytes):out.extend(p)
        else:
            off,n=p;req(off+n<=len(source),"unavailable original bytes")
            out.extend(source[off:off+n])
    return bytes(out)
def resolve(ops,source):
    out=[]
    for p in ops:
        if isinstance(p,bytes):out.append(p)
        else:out.extend(sliceops(source,*p))
    return out
def writeops(seq,off,new):
    sz=sum(map(plen,seq));n=sum(map(plen,new))
    req(0<=off<=sz,"write outside source")
    return sliceops(seq,0,off)+new+sliceops(seq,min(off+n,sz),max(0,sz-off-n))
def normalized(s):
    out=[]
    for p in s:
        if not plen(p):continue
        if out and isinstance(p,bytes) and isinstance(out[-1],bytes):out[-1]+=p
        elif out and isinstance(p,tuple) and isinstance(out[-1],tuple) and out[-1][0]+out[-1][1]==p[0]:
            a,n=out[-1];out[-1]=(a,n+p[1])
        else:out.append(p)
    return out
def vint(n):
    req(n>=0,"negative varint");a=[n&127];n>>=7
    while n:a.append(128|(n&127));n>>=7
    return bytes(reversed(a))
def windows(s):
    cur=[];total=0;lo=hi=None
    for p in s:
        at=0
        while at<plen(p):
            n=min(LIMIT-total,plen(p)-at)
            if not isinstance(p,bytes):
                start=p[0]+at
                if lo is not None and (start<hi-LIMIT or start>=lo+LIMIT):
                    yield cur;cur=[];total=0;lo=hi=None;continue
                if lo is not None:n=min(n,min(lo,start)+LIMIT-start)
                if not n:
                    yield cur;cur=[];total=0;lo=hi=None;continue
                lo=start if lo is None else min(lo,start)
                hi=start+n if hi is None else max(hi,start+n)
                req(hi-lo<=LIMIT,"source window too large")
            cur.append(cut(p,at,n));at+=n;total+=n
            if total==LIMIT:
                yield cur;cur=[];total=0;lo=hi=None
    if cur:yield cur
def window_bytes(w):
    copies=[p for p in w if isinstance(p,tuple)]
    lo=min((p[0] for p in copies),default=0);hi=max((p[0]+p[1] for p in copies),default=0)
    req(hi-lo<=LIMIT,"window size")
    data=bytearray();ins=bytearray();addr=bytearray()
    for p in w:
        if isinstance(p,bytes):data+=p;ins+=b"\x01"+vint(len(p))
        else:ins+=b"\x13"+vint(p[1]);addr+=vint(p[0]-lo)
    body=vint(sum(map(plen,w)))+b"\0"+vint(len(data))+vint(len(ins))+vint(len(addr))+data+ins+addr
    return (b"\x01"+vint(hi-lo)+vint(lo) if copies else b"\0")+vint(len(body))+body
def readv(f):
    v=0
    for _ in range(10):
        b=f.read(1);req(bool(b),"truncated varint")
        v=(v<<7)|(b[0]&127)
        if b[0]<128:return v
    raise ValueError("oversized varint")
def verify_mapping(path,source_size,target_size,seq):
    parsed=[];count=0
    with path.open("rb") as fp:
        req(fp.read(5)==b"\xd6\xc3\xc4\x00\x00","VCDIFF header")
        while flag:=fp.read(1):
            req(flag in (b"\0",b"\1"),"window flag")
            if flag==b"\1":
                sl,sp=readv(fp),readv(fp)
                req(0<sl<=LIMIT and sp+sl<=source_size,"source range")
            else:sl=sp=0
            n=readv(fp);raw=fp.read(n);req(len(raw)==n,"truncated window")
            w=io.BytesIO(raw);tl=readv(w);req(0<tl<=LIMIT and w.read(1)==b"\0","target window")
            dl,il,al=readv(w),readv(w),readv(w)
            req(dl+il+al==n-w.tell(),"section lengths")
            d,i,a=[io.BytesIO(w.read(k)) for k in (dl,il,al)]
            produced=0
            while op:=i.read(1):
                k=readv(i);req(0<k<=tl-produced,"operation length")
                if op==b"\1":
                    p=d.read(k);req(len(p)==k,"literal length")
                elif op==b"\x13":
                    pos=readv(a);req(pos+k<=sl,"copy range");p=(sp+pos,k)
                else:raise ValueError("unsupported opcode")
                parsed.append(p);produced+=k
            req(produced==tl and not d.read(1) and not a.read(1),"section mismatch")
            count+=1
    req(normalized(parsed)==seq and sum(map(plen,parsed))==target_size,"mapping mismatch")
    return count
def build(archive,source,output,allow_prefix=False):
    req(sha(archive.read_bytes())==ARCHIVE,"FULL ZIP mismatch")
    req(not output.exists(),"output exists")
    with zipfile.ZipFile(archive) as z,source.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
        m=json.loads(z.read("assets/manifest.json"))
        req(m["original"]["source_sha256"]==JP and m["original"]["source_bytes"]==854360064 and m["target_size"]==862769152 and len(m["stages"])==33,"manifest")
        if not allow_prefix:req(len(mm)==854360064 and sha(mm)==JP,"original ISO mismatch")
        else:req(0<len(mm)<=854360064,"invalid prefix size")
        def get(name):return z.read("assets/"+name)
        base=get(m["original"]["delta"]);req(sha(base)==m["base_delta_sha"],"base delta hash")
        seq=parse(gzip.decompress(base))
        req(sum(map(plen,seq))==m["original"]["target_bytes"],"base size")
        req(all(isinstance(p,bytes) or p[0]+p[1]<=854360064 for p in seq),"base copy bounds")
        checked=0
        for stage in m["stages"]:
            for r in stage["rows"]:
                off=r["offset"];old=sliceops(seq,off,r["source_bytes"])
                req(sha(evalops(old,mm))==r["source_sha256"],"row preimage: "+r["name"])
                d=get(r["delta"]);req(sha(d)==r["delta_sha256"],"row delta hash")
                new=resolve(parse(gzip.decompress(d)),old)
                req(sum(map(plen,new))==r["target_bytes"] and sha(evalops(new,mm))==r["target_sha256"],"row target: "+r["name"])
                seq=writeops(seq,off,new)
                if r.get("size_offset"):
                    o=r["size_offset"]
                    pre=struct.pack("<I",r["source_size_value"])+struct.pack(">I",r["source_size_value"])
                    req(evalops(sliceops(seq,o,8),mm)==pre,"ISO9660 preimage")
                    val=struct.pack("<I",r["size_value"])+struct.pack(">I",r["size_value"])
                    seq=writeops(seq,o,[val])
                checked+=1
        req(checked==77 and sum(map(plen,seq))==m["target_size"],"final inventory")
        seq=normalized(seq)
        tmp=output.with_name(output.name+".partial");req(not tmp.exists(),"temporary exists")
        try:
            with tmp.open("xb") as fo:
                fo.write(b"\xd6\xc3\xc4\x00\x00")
                for w in windows(seq):fo.write(window_bytes(w))
            count=verify_mapping(tmp,854360064,862769152,seq)
            req(count==206 and tmp.stat().st_size==17152859 and sha(tmp.read_bytes())==TARGET,"patch identity")
            tmp.rename(output)
        except BaseException:
            tmp.unlink(missing_ok=True);raise
        print("77 rows validated; 206 windows; SHA-256",TARGET)
        if allow_prefix:print("Prefix-only verification; full ISO hash and runtime not certified.")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("full_zip",type=pathlib.Path);p.add_argument("original",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    p.add_argument("--allow-prefix",action="store_true",help="diagnostic only: validate row preimages, not complete ISO hash")
    a=p.parse_args();build(a.full_zip,a.original,a.output,a.allow_prefix)
