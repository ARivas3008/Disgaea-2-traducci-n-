#!/usr/bin/env python3
"""Disgaea 2 Portable JP: inspect, extract and rebuild START_JP.LZS in EDAT.
Python 3.10+, no dependencies. Work on copies. No executable modifications."""
import argparse, hashlib, json, struct
from pathlib import Path

def sha(x): return hashlib.sha256(x).hexdigest()
def u32(x,p): return struct.unpack_from("<I",x,p)[0]
def put(x,p,v): struct.pack_into("<I",x,p,v)
def require(ok,msg):
    if not ok: raise ValueError(msg)

def decode(s):
    require(len(s)>=16 and s[:4]==b"dat\0","Not a dat LZS")
    size,packed=struct.unpack_from("<II",s,4); m=s[12]
    require(packed==len(s)-4,"Bad compressed size")
    out=bytearray(); i=16
    while i<len(s):
        b=s[i]; i+=1
        if b!=m: out.append(b); continue
        require(i<len(s),"Truncated escape")
        d=s[i]; i+=1
        if d==m: out.append(m); continue
        require(i<len(s),"Truncated copy")
        l=s[i]; i+=1
        if d>m: d-=1
        require(0<d<=len(out) and l>0,"Invalid copy")
        out.extend((out[-d:]*((l+d-1)//d))[:l] if l>d else out[len(out)-d:len(out)-d+l])
        require(len(out)<=size,"Output overflow")
    require(len(out)==size,"Bad decompressed size")
    return bytes(out)

def literals(data,m):
    return data.replace(bytes([m]),bytes([m,m]))

def encode_like(s,old,new):
    """Preserve original LZS tokens when their output remains valid.
    For changed length use a valid literal stream, deliberately not automatic."""
    require(len(old)==len(new),"Length changed; rebuild with a compatible external compressor first")
    m=s[12]; out=bytearray(s[:16]); i=16; p=0
    while i<len(s):
        j=i; b=s[i]; i+=1
        if b!=m:
            l=1; valid=new[p]==b
        else:
            d=s[i];i+=1
            if d==m: l=1;valid=new[p]==m
            else:
                l=s[i];i+=1
                if d>m:d-=1
                valid=new[p:p+l]==new[p-d:p-d+l]
        if valid: out.extend(s[j:i])
        else: out.extend(literals(new[p:p+l],m))
        p+=l
    require(p==len(new),"Token length mismatch")
    put(out,8,len(out)-4)
    result=bytes(out)
    require(decode(result)==new,"Compression roundtrip failed")
    return result

def index(raw):
    count=u32(raw,0); h=16+32*count; p=h; rows={}
    require(0<count<1000 and h<=len(raw),"Invalid inner header")
    for j in range(count):
        t=16+32*j; e=h+u32(raw,t)
        n=raw[t+4:t+32].split(b"\0",1)[0].decode("ascii")
        require(p<=e<=len(raw) and n and n not in rows,"Invalid inner entry")
        rows[n]=(p,e);p=e
    require(p==len(raw),"Inner archive trailing bytes")
    return rows

def entries(ed):
    require(ed[:8]==b"NISPACK\0","Not NISPACK")
    count=u32(ed,12); require(0<count<1000,"Bad NISPACK count")
    rows={}
    for j in range(count):
        t=16+44*j; n=ed[t:t+32].split(b"\0",1)[0].decode("ascii")
        p,l,meta=struct.unpack_from("<III",ed,t+32)
        require(p>=16+44*count and p+l<=len(ed) and n not in rows,"Bad EDAT entry")
        rows[n]=(t,p,l,meta)
    return rows

def get(ed,n="start_jp.lzs"):
    _,p,l,_=entries(ed)[n];return ed[p:p+l]

def replace_start(ed,s):
    rows=entries(ed); t,p,l,_=rows["start_jp.lzs"]
    # All supplied JP variants have START as final entry. Refuse other layouts.
    require(p+l==len(ed) and all(q+z<=p for n,(_,q,z,_) in rows.items() if n!="start_jp.lzs"),"START is not final")
    out=bytearray(ed[:p]);put(out,t+36,len(s));out.extend(s)
    out=bytes(out)
    require(get(out)==s,"EDAT roundtrip failed")
    for n,(_,q,z,_) in rows.items():
        if n!="start_jp.lzs": require(get(out,n)==ed[q:q+z],"Other EDAT asset changed")
    return out

def assets(raw): return {n:raw[p:e] for n,(p,e) in index(raw).items()}
def load_start(path):
    b=Path(path).read_bytes()
    return get(b) if b[:8]==b"NISPACK\0" else b

def patch_one(ed,base=None,translated=None,overrides=None,probe=False):
    s=get(ed); raw=decode(s); idx=index(raw); data=bytearray(raw); changed=[]; blocked=[]
    for n,(p,e) in idx.items():
        current=raw[p:e]; target=None
        if probe and n=="HABIT.dat":
            old="無職".encode("cp932"); new="Sin oficio".encode("ascii")
            require(current[8:12]==old and current[12:8+len(new)+1]==b"\0"*(len(new)-3),"Unexpected HABIT record")
            target=bytearray(current);target[8:8+len(new)+1]=new+b"\0";target=bytes(target)
        if base is not None and n in base and n in translated and base[n]!=translated[n]:
            if current==base[n] and len(current)==len(translated[n]):target=translated[n]
            else:blocked.append(n)
        if overrides and n in overrides:
            target=overrides[n]
            if n in blocked:blocked.remove(n)
        if target is not None and target!=current:
            require(len(target)==len(current),f"{n}: replacement length mismatch")
            data[p:e]=target;changed.append(n)
    if base is not None:
        blocked.extend(n for n in translated if n not in idx and translated[n]!=base.get(n))
    ss=encode_like(s,raw,bytes(data)) if changed else s
    out=replace_start(ed,ss)
    require(assets(decode(get(out)))==assets(bytes(data)),"Asset verification failed")
    return out,{"changed":changed,"blocked":blocked,"original_sha256":sha(ed),"output_sha256":sha(out),"start_sha256":sha(ss),"start_size":len(ss)}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("inspect");p.add_argument("file",type=Path)
    p=sub.add_parser("extract");p.add_argument("file",type=Path);p.add_argument("output",type=Path)
    p=sub.add_parser("patch");p.add_argument("dlc_dir",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--base",type=Path);p.add_argument("--translated",type=Path)
    p.add_argument("--overrides",type=Path,help="subdirectories named with full SHA256 of original START, containing exact-size asset files")
    p.add_argument("--probe",action="store_true",help="Experimental HABIT.dat change, not full translation")
    p.add_argument("--allow-partial",action="store_true")
    a=ap.parse_args()
    if a.cmd in ("inspect","extract"):
        b=a.file.read_bytes();s=load_start(a.file);r=decode(s); aa=assets(r)
        if a.cmd=="inspect":
            print(json.dumps({"start_sha256":sha(s),"compressed":len(s),"raw":len(r),"assets":{n:{"size":len(x),"sha256":sha(x)} for n,x in aa.items()}},indent=2))
        else:
            a.output.mkdir(parents=True,exist_ok=True)
            for n,x in aa.items():
                require(Path(n).name==n,"Unsafe filename");(a.output/n).write_bytes(x)
        return
    require(a.dlc_dir.resolve()!=a.output.resolve(),"Output must differ from input")
    require(bool(a.base)==bool(a.translated),"Provide both --base and --translated")
    require(a.probe or a.base or a.overrides,"Select a patch source")
    require(not(a.probe and (a.base or a.overrides)),"Probe must be standalone")
    base=assets(decode(load_start(a.base))) if a.base else None
    translated=assets(decode(load_start(a.translated))) if a.translated else None
    paths=sorted(a.dlc_dir.glob("DL_JP_*.EDAT"))
    require(paths,"No JP EDAT files found")
    report={}; outputs=[]
    for path in paths:
        ed=path.read_bytes(); s=get(ed); over={}
        if a.overrides:
            folder=a.overrides/sha(s)
            if folder.is_dir():over={f.name:f.read_bytes() for f in folder.iterdir() if f.is_file()}
            require(not(set(over)-set(index(decode(s)))),"Unknown override name")
        out,info=patch_one(ed,base,translated,over,a.probe);report[path.name]=info;outputs.append((path.name,out))
    blocked={k:v["blocked"] for k,v in report.items() if v["blocked"]}
    a.output.mkdir(parents=True,exist_ok=True)
    (a.output/"patch_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    if blocked and not a.allow_partial:
        raise SystemExit("Unresolved variant-specific assets; report written, no EDAT written. Provide overrides or --allow-partial.")
    for n,x in outputs:(a.output/n).write_bytes(x)
    print(f"{len(outputs)} EDAT files verified and written; {len(blocked)} with unresolved replacements")
if __name__=="__main__":main()

