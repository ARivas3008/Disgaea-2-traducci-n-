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

def apply_verified_atlas37(stage):
    manifest=json.loads(Path(__file__).with_name("overlay.json").read_text(encoding="utf-8"))
    if manifest["format"]!="D2-NATIVE-ATLAS37-1" or len(manifest["records"])!=4:
        raise ValueError("manifest")
    c=base64.b64decode(manifest["xor_zlib_base64"],validate=True)
    if sha(c)!="7490fbd36b38d06d96e1d775f4fd28ca3595456498c306670a5beb8cc3dcaa56":
        raise ValueError("delta hash")
    d=zlib.decompress(c)
    if len(d)!=4096: raise ValueError("delta length")
    oldsha="e3eeb7a99d26b33c940ae48ac521f86e515ad9987c388c0ee7d09ef59c141d64"
    newsha="dc26d3536a441f25d902d7a5d1a53325eb691250277d2f240d79ace114cb802b"
    targets=[("anm8709.dat",502256,301552,297456),("anm8808.dat",286208,48048,43952),("anm8609.dat",319088,85616,81520),("anm8908.dat",391440,144368,140272)]
    with Path(stage).open("r+b") as f:
        inventory=list(members(f,"ANMPACK.DAT"))
        pending=[]; verified=[]
        for name,size,relative,clut in targets:
            matches=[r for r in inventory if r[1]==name]
            if len(matches)!=1 or matches[0][3]!=size: raise ValueError("member mismatch: "+name)
            base=matches[0][2]; offset=base+relative
            if relative+4096>size or clut+1024>size: raise ValueError("bounds")
            if sha(read(f,base+clut,1024))!="e3f1af654be21e748a3e4560d6091474980d8d3162b5c0fa86afe80dbcce07fa":
                raise ValueError("palette mismatch: "+name)
            old=read(f,offset,4096); h=sha(old)
            verified.append(offset)
            if h==newsha: continue
            if h!=oldsha: raise ValueError("plane mismatch: "+name)
            new=bytes(a^b for a,b in zip(old,d))
            if sha(new)!=newsha: raise ValueError("target mismatch")
            pending.append((offset,new))
        for offset,new in pending:
            f.seek(offset); f.write(new)
        f.flush(); os.fsync(f.fileno())
        for offset in verified:
            if sha(read(f,offset,4096))!=newsha: raise ValueError("readback mismatch")
    return len(pending)
