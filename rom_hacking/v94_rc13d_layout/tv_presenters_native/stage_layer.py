"""Verified candidate layer for a PRIVATE cumulative staging ISO, not a release patcher."""
import base64, hashlib, json, os, struct, sys, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from auditar_iso import read, record, walk, u32

def sha(b):
    return hashlib.sha256(b).hexdigest()

def members(f, pack):
    entries = {p.rsplit("/",1)[-1]:(l*2048,s) for p,l,s,fl in
               walk(f,*record(read(f,16*2048,2048)[156:])[:2]) if not fl&2}
    off,size = entries[pack]
    h = read(f,off,16)
    if h[:8] != b"NISPACK\0":
        raise ValueError("NISPACK magic")
    c = u32(h,12)
    if 16+c*44 > size:
        raise ValueError("NISPACK table")
    t = read(f,off+16,c*44)
    for i in range(c):
        a,n,_ = struct.unpack_from("<III",t,i*44+32)
        if a < 16+c*44 or a+n > size:
            raise ValueError("NISPACK member bounds")
        nm = t[i*44:i*44+32].split(b"\0")[0].decode()
        yield i,nm,off+a,n

# Use only on a private staging copy. No independent release patcher.
def unswizzle(raw,w,h,sw):
    if not sw: return bytearray(raw)
    out=bytearray(w*h); pos=0
    for y in range(0,h,8):
        for x in range(0,w,16):
            for dy in range(8):
                a=(y+dy)*w+x
                out[a:a+16]=raw[pos:pos+16];pos+=16
    return out

def swizzle(raw,w,h,sw):
    if not sw:return bytes(raw)
    return b"".join(raw[(y+dy)*w+x:(y+dy)*w+x+16]
                    for y in range(0,h,8) for x in range(0,w,16)
                    for dy in range(8))

def apply_verified_tv_presenters(stage):
    j=json.loads(Path(__file__).with_name("overlay.json").read_text(encoding="utf-8"))
    if j["format"]!="D2-NATIVE-TV-PRESENTERS-1" or len(j["groups"])!=5:
        raise ValueError("manifest")
    comp=base64.b64decode(j["payload_zlib_base64"],validate=True)
    if sha(comp)!="42e734fde644383dd6f467b9fc13db931afa1b14f5fe2e88f58f8aef807afc82":
        raise ValueError("payload hash")
    payload=zlib.decompress(comp)
    if len(payload)!=12132:raise ValueError("payload size")
    pos=0; rectangles={}
    for id,y,x,h,w in j["rectangles"]:
        n=h*w; p=payload[pos:pos+n];pos+=n
        if len(p)!=n:raise ValueError("rectangle size")
        rectangles.setdefault(id,[]).append((y,x,h,w,p))
    if pos!=len(payload):raise ValueError("payload tail")
    with Path(stage).open("r+b") as f:
        inv=list(members(f,"ANMPACK.DAT"));pending=[];verified=[]
        for g in j["groups"]:
            w,h,sw=g["width"],g["height"],g["swizzle"];n=w*h
            for r in g["records"]:
                name=r["member"];matches=[q for q in inv if q[1]==name]
                if len(matches)!=1 or matches[0][3]!=r["member_size"]:raise ValueError("member: "+name)
                _,_,base,size=matches[0];off=r["relative_offset"];clut=r["relative_palette"]
                if off<0 or clut<0 or off+n>size or clut+1024>size:raise ValueError("bounds")
                if sha(read(f,base+clut,1024))!=g["palette_sha256"]:raise ValueError("CLUT: "+name)
                old=read(f,base+off,n);oh=sha(old);verified.append((base+off,n,g["sha256_modified"]))
                if oh==g["sha256_modified"]:continue
                if oh!=g["sha256_original"]:raise ValueError("plane: "+name)
                a=unswizzle(old,w,h,sw)
                for group in g["rectangle_groups"]:
                    for y,x,rh,rw,p in rectangles[group]:
                        if min(y,x)<0 or y+rh>h or x+rw>w:raise ValueError("rectangle bounds")
                        for dy in range(rh):
                            z=(y+dy)*w+x
                            a[z:z+rw]=p[dy*rw:(dy+1)*rw]
                new=swizzle(a,w,h,sw)
                if sha(new)!=g["sha256_modified"]:raise ValueError("target: "+name)
                pending.append((base+off,new))
        if len(verified)!=18:raise ValueError("occurrence count")
        ordered=sorted((o,o+n) for o,n,_ in verified)
        if any(a[1]>b[0] for a,b in zip(ordered,ordered[1:])):raise ValueError("overlap")
        for off,new in pending:
            f.seek(off);f.write(new)
        f.flush();os.fsync(f.fileno())
        for off,n,target in verified:
            if sha(read(f,off,n))!=target:raise ValueError("readback")
    return len(pending)
