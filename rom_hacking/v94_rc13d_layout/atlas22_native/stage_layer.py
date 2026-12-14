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

def apply_verified_atlas22(stage):
    manifest = json.loads(Path(__file__).with_name("overlay.json").read_text(encoding="utf-8"))
    if manifest["format"] != "D2-NATIVE-ATLAS22-1" or len(manifest["records"]) != 1:
        raise ValueError("manifest format")
    rec = manifest["records"][0]
    comp = base64.b64decode(rec["xor_zlib_base64"],validate=True)
    if sha(comp) != "1bc2c72f33bbbdee8d53f763468d9eedc43785d5d518eb59c6933631052ea572":
        raise ValueError("delta hash")
    d = zlib.decompress(comp)
    if len(d) != 32768:
        raise ValueError("delta size")
    with Path(stage).open("r+b") as f:
        matches = [q for q in members(f,"ANMPACK.DAT") if q[1]=="anm7710.dat"]
        if len(matches)!=1 or matches[0][3]!=168896:
            raise ValueError("member mismatch")
        _,_,base,_=matches[0]
        if sha(read(f,base+960,1024)) != "92bb6aaacb564c0063f3ba568c95b93f08a73d700464f4de0ff8cc951242e607":
            raise ValueError("palette mismatch")
        offset=base+5056
        old=read(f,offset,32768)
        if sha(old)=="6a54ae6f3f1df0d288b2daadb081956aeaa1c352d3cb039d2c088ac6b4181239":
            return "already applied"
        if sha(old)!="4906045744995c4bf7e10d87fdb1a15085dccef4f3c1e6618b9a57cdb520e6e4":
            raise ValueError("plane mismatch")
        new=bytes(a^b for a,b in zip(old,d))
        if sha(new)!="6a54ae6f3f1df0d288b2daadb081956aeaa1c352d3cb039d2c088ac6b4181239":
            raise ValueError("target mismatch")
        f.seek(offset)
        f.write(new)
        f.flush()
        os.fsync(f.fileno())
        if sha(read(f,offset,32768))!="6a54ae6f3f1df0d288b2daadb081956aeaa1c352d3cb039d2c088ac6b4181239":
            raise ValueError("readback mismatch")
        return "applied"
