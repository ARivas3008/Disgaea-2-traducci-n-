"""Native sys5 TXP delta and localized same-size LZS encoding.
Use in a private staging workflow, not as an independent release patcher.
"""
import base64, bisect, hashlib, json, struct, zlib, sys
from collections import defaultdict, deque
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"tools"))
from auditar_iso import lzs

def sha(b): return hashlib.sha256(b).hexdigest()

def encode_span(data,start,end,target,key):
    h=defaultdict(deque)
    def add(i):
        if i+3<=end: h[data[i:i+3]].append(i)
    for i in range(max(0,start-254),start):add(i)
    tokens=[];i=start;cost=0
    while i<end:
        best=0;dist=0;lim=min(255,end-i)
        if lim>=4:
            q=h[data[i:i+3]]
            while q and q[0]<i-254:q.popleft()
            for j in reversed(q):
                n=3
                while n<lim and data[j+n]==data[i+n]:n+=1
                if n>best:best=n;dist=i-j
                if n==lim:break
        if best>=4:tokens.append((i,best,dist));cost+=3;n=best
        else:tokens.append((i,1,0));cost+=1+(data[i]==key);n=1
        for j in range(i,i+n):add(j)
        i+=n
    extra=target-cost
    if extra<0:return None
    b=bytearray()
    def literal(i):
        b.append(data[i])
        if data[i]==key:b.append(key)
    for p,n,d in tokens:
        if not d:literal(p);continue
        while extra and n>3:
            c=1+(data[p]==key)
            if c>extra:break
            literal(p);p+=1;n-=1;extra-=c
        b.extend((key,d+(d>=key),n))
    return bytes(b) if not extra and len(b)==target else None

def patch_pack(packed):
    m=json.loads(Path(__file__).with_name("overlay.json").read_text())
    if m["format"]!="D2-NATIVE-SYS5-1":raise ValueError("manifest")
    d=zlib.decompress(base64.b64decode(m["xor_zlib_base64"],validate=True))
    if len(d)!=16464:raise ValueError("delta length")
    if sha(base64.b64decode(m["xor_zlib_base64"],validate=True))!=m["delta_sha256"]:raise ValueError("delta hash")
    raw=lzs(packed)
    count=struct.unpack_from("<I",raw)[0];base=16+32*count
    if base>len(raw):raise ValueError("member table")
    prev=0;matches=[]
    for k in range(count):
        end=struct.unpack_from("<I",raw,16+32*k)[0]
        if not prev<=end<=len(raw)-base:raise ValueError("member bounds")
        name=raw[20+32*k:48+32*k].split(b"\0")[0]
        if name==b"sys5.txp":matches.append((base+prev,base+end))
        prev=end
    if prev!=len(raw)-base or len(matches)!=1:raise ValueError("member table")
    st,en=matches[0];old=raw[st:en]
    if sha(old)==m["sha256_modified"]:return packed
    if len(old)!=16464 or sha(old)!=m["sha256_original"]:raise ValueError("sys5 preimage conflict")
    new=bytes(a^b for a,b in zip(old,d))
    if sha(new)!=m["sha256_modified"] or new[:80]!=old[:80]:raise ValueError("sys5 target")
    dest=raw[:st]+new+raw[en:]
    key=struct.unpack_from("<I",packed,12)[0]
    if key>255:raise ValueError("escape")
    bounds=[(0,16)];ip=16;op=0
    while ip<len(packed):
        a=packed[ip];ip+=1
        if a!=key:op+=1
        else:
            b=packed[ip];ip+=1
            if b==key:op+=1
            else:op+=packed[ip];ip+=1
        bounds.append((op,ip))
    if op!=len(raw):raise ValueError("token length")
    changes=[i for i,v in enumerate(d) if v]
    first=st+changes[0];last=st+changes[-1]+1
    for pad in (0,256,1024,4096,16384,65536):
        j0=bisect.bisect_right(bounds,(max(0,first-pad),10**10))-1
        j1=bisect.bisect_left(bounds,(min(len(raw),last+254+pad),0))
        a0,b0=bounds[j0];a1,b1=bounds[j1]
        enc=encode_span(dest,a0,a1,b1-b0,key)
        if enc is None:continue
        result=packed[:b0]+enc+packed[b1:]
        if len(result)!=len(packed) or lzs(result)!=dest:raise ValueError("LZS readback")
        return result
    raise ValueError("no exact-size LZS span")
