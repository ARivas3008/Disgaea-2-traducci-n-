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

def apply_verified_atlas142(stage):
    manifest = json.loads(Path(__file__).with_name("overlay.json").read_text(encoding="utf-8"))
    if manifest["format"] != "D2-NATIVE-ATLAS142-1" or len(manifest["records"]) != 1:
        raise ValueError("manifest format")
    rec = manifest["records"][0]
    comp = base64.b64decode(rec["xor_zlib_base64"],validate=True)
    if sha(comp) != "12b7fda5cd8dfc655ae8af75513f906469e6693762e322e42c176bda04350c96":
        raise ValueError("delta hash")
    d = zlib.decompress(comp)
    if len(d) != 32768:
        raise ValueError("delta size")
    with Path(stage).open("r+b") as f:
        matches = [q for q in members(f,"ANMPACK.DAT") if q[1]=="anm7211.dat"]
        if len(matches)!=1 or matches[0][3]!=270784:
            raise ValueError("member mismatch")
        _,_,base,_=matches[0]
        if sha(read(f,base+1472,1024)) != "8ab4f7d77c287fcd358061f9820f6a35ee3a500d82389023a3993265b0cc1a5d":
            raise ValueError("palette mismatch")
        offset=base+8640
        old=read(f,offset,32768)
        if sha(old)=="d306c61f2d094828ff1f2a9b8569d395c5213e3e13db025168b48b8b2e7281a3":
            return "already applied"
        if sha(old)!="5018b724a1359ce35684d61fc2ad85ae6f316b41a4018b60bdc4d096247ef2b9":
            raise ValueError("plane mismatch")
        new=bytes(a^b for a,b in zip(old,d))
        if sha(new)!="d306c61f2d094828ff1f2a9b8569d395c5213e3e13db025168b48b8b2e7281a3":
            raise ValueError("target mismatch")
        f.seek(offset)
        f.write(new)
        f.flush()
        os.fsync(f.fileno())
        if sha(read(f,offset,32768))!="d306c61f2d094828ff1f2a9b8569d395c5213e3e13db025168b48b8b2e7281a3":
            raise ValueError("readback mismatch")
        return "applied"
