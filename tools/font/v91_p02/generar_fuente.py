#!/usr/bin/env python3
"""FontB V91-P02: generate ISO and DLC deltas without distributing original assets."""
import argparse,base64,hashlib,json,struct,subprocess,tempfile,zlib
from pathlib import Path
import numpy as np
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(b):return base64.b64encode(zlib.compress(b,9)).decode()
def dec(b):return zlib.decompress(base64.b64decode(b,validate=True))
def xor(a,b):
    if len(a)!=len(b):raise ValueError("Length mismatch")
    return bytes(x^y for x,y in zip(a,b))
def lzs(x):
    size,insize,key=struct.unpack_from("<III",x,4)
    if x[:4]!=b"dat\0" or len(x)!=insize+4 or key>255:raise ValueError("LZS header")
    y=bytearray();i=16
    while i<len(x):
        a=x[i];i+=1
        if a!=key:y.append(a);continue
        d=x[i];i+=1
        if d==key:y.append(d);continue
        if d>key:d-=1
        n=x[i];i+=1
        if not 0<d<=len(y):raise ValueError("LZS backref")
        y.extend((y[-d:]*((n+d-1)//d))[:n])
    if len(y)!=size:raise ValueError("LZS size")
    return bytes(y)
def members(b):
    n=struct.unpack_from("<I",b)[0];base=16+32*n;prev=0;out={}
    for i in range(n):
        e=struct.unpack_from("<I",b,16+32*i)[0]
        name=b[20+32*i:48+32*i].split(b"\0")[0].decode()
        if not prev<=e<=len(b)-base or name in out:raise ValueError("Member bounds")
        out[name]=(base+prev,base+e);prev=e
    if base+prev!=len(b):raise ValueError("Container size")
    return out
def patchfont(y,recipe):
    m=members(y);a=bytearray(y)
    for n,d in recipe["source_font_hashes"].items():
        s,e=m[n]
        if sha(y[s:e])!=d:raise ValueError(n+" source mismatch")
    s,e=m["FontB0001.txp"];raw=y[s:e]
    plane=np.frombuffer(raw[1040:],np.uint8).reshape(64,16,8,16).transpose(0,2,1,3).reshape(512,256)
    p=np.empty((512,512),np.uint8);p[:,::2]=plane&15;p[:,1::2]=plane>>4
    tiles=np.frombuffer(dec(recipe["tiles_zlib_base64"]),np.uint8).reshape(-1,14,7)
    for i,(index,metric) in enumerate(zip(recipe["indices"],recipe["metrics"])):
        gid=recipe["first_glyph"]+i
        q,j=divmod(gid,1296);r,c=divmod(j,36)
        if q!=1 or p[14*r:14*r+14,14*c:14*c+14].any():raise ValueError("Occupied cell")
        tile=p[14*r:14*r+14,14*c:14*c+14];tile[:,::2]=tiles[i]&15;tile[:,1::2]=tiles[i]>>4
        for name,value in [("fontB.fnt",gid),("fontB.ftd",int(metric,16))]:
            pos=m[name][0]+2*index
            if struct.unpack_from("<H",a,pos)[0]:raise ValueError("Occupied index")
            struct.pack_into("<H",a,pos,value)
    plane=p[:,::2]|(p[:,1::2]<<4)
    a[s:e]=raw[:1040]+plane.reshape(64,8,16,16).transpose(0,2,1,3).tobytes()
    for n,d in recipe["modified_font_hashes"].items():
        s,e=m[n]
        if sha(a[s:e])!=d:raise ValueError(n+" target mismatch")
    return bytes(a),m["fontB.fnt"][0]-8926912
def boundaries(x):
    key=x[12];i=16;j=0;ips=[i];ops=[j]
    while i<len(x):
        if x[i]!=key:i+=1;j+=1
        elif x[i+1]==key:i+=2;j+=1
        else:j+=x[i+2];i+=3
        ips.append(i);ops.append(j)
    return ips,ops
def replace(x,recipe,encoder):
    y=lzs(x);z,shift=patchfont(y,recipe)
    ips,ops=boundaries(x)
    left=int(np.searchsorted(ops,8800000+shift,side="right")-1)
    right=int(np.searchsorted(ops,9244000+shift,side="left"))
    lo,hi=ops[left],ops[right];s,e=ips[left],ips[right];prefix=min(lo,254)
    if y[:lo]!=z[:lo] or y[hi:]!=z[hi:]:raise ValueError("Outside region")
    with tempfile.TemporaryDirectory() as t:
        a=Path(t)/"in";b=Path(t)/"out";a.write_bytes(z[lo-prefix:hi])
        subprocess.run([str(encoder.resolve()),str(a),str(b),str(x[12]),str(e-s+16),str(prefix)],check=True)
        v=b.read_bytes()
    out=x[:s]+v+x[e:]
    if len(out)!=len(x) or lzs(out)!=z:raise ValueError("Recompression failed")
    return out,s,e
def write(p,j):
    with p.open("x",encoding="utf-8") as f:json.dump(j,f,ensure_ascii=False,indent=2);f.write("\n")
def make_iso(iso,base,recipe,encoder):
    j=json.loads(base.read_text())
    if j["modified_iso_sha256"]!="07a1d69f293583c123719fa47a14acaf61e04ad9c8f73a85282aa3ffea11e04f":raise ValueError("Visual04 required")
    r=next(r for r in j["records"] if r["name"].upper()=="START_JP.LZS")
    with iso.open("rb") as f:f.seek(r["offset"]);original=f.read(r["size"])
    x=xor(original,dec(r["xor_zlib_base64"]))
    if sha(original)!=r["sha256_original"] or sha(x)!=r["sha256_modified"]:raise ValueError("START mismatch")
    y,_,_=replace(x,recipe,encoder)
    if sha(y)!="a783f04f964689d684b4e4450e306bd463bec67e47cc07c2ea61a10d30e06f60":raise ValueError("START target mismatch")
    d=xor(original,y);r.update(sha256_modified=sha(y),changed_bytes=sum(c!=0 for c in d),xor_zlib_base64=enc(d))
    h=hashlib.sha256();h0=hashlib.sha256()
    with iso.open("rb") as f:
        for r in sorted(j["records"],key=lambda r:r["offset"]):
            left=r["offset"]-f.tell()
            if left<0:raise ValueError("Overlapping ranges")
            while left:
                b=f.read(min(left,4<<20))
                if not b:raise ValueError("Truncated ISO")
                h.update(b);h0.update(b);left-=len(b)
            b=f.read(r["size"]);d=dec(r["xor_zlib_base64"])
            v=xor(b,d)
            if sha(b)!=r["sha256_original"] or sha(v)!=r["sha256_modified"]:raise ValueError("Range mismatch")
            h.update(v);h0.update(b)
        for b in iter(lambda:f.read(4<<20),b""):h.update(b);h0.update(b)
    if h0.hexdigest()!=j["iso_sha256"] or h.hexdigest()!="14b47085095b7d4ec09520c6baf862540fb53fc6f5c1489b803534e420359432":raise ValueError("ISO target mismatch")
    j["modified_iso_sha256"]=h.hexdigest()
    return j
def make_dlc(src,base,recipe,encoder):
    j=json.loads(base.read_text());delta=dec(j["delta_zlib_base64"])
    out={"format":"D2-DLC-XOR-2","game":"ULJS00183","records":[],"pbp":j["pbp"]}
    for r in j["records"]:
        b=(src/r["files"][0]).read_bytes()
        if sha(b)!=r["sha256_original"]:raise ValueError("DLC original")
        for n in r["files"]:
            if (src/n).read_bytes()!=b:raise ValueError(n+" original")
        # Previous DLC visual 01 delta first.
        o=r["offset"];v=b[:o]+xor(b[o:o+len(delta)],delta)+b[o+len(delta):]
        if sha(v)!=r["sha256_modified"]:raise ValueError("DLC visual01 mismatch")
        st=sz=None
        for i in range(struct.unpack_from("<I",b,12)[0]):
            pos=16+i*44
            if b[pos:pos+32].split(b"\0")[0].lower()==b"start_jp.lzs":st,sz=struct.unpack_from("<II",b,pos+32)
        if st is None or st+sz>len(v):raise ValueError("START range")
        new,s,e=replace(v[st:st+sz],recipe,encoder)
        y=v[:st]+new+v[st+sz:]
        d=xor(b,y);lo=st+s;hi=o+r["length"]
        if any(d[:lo]) or any(d[hi:]):raise ValueError("DLC delta bounds")
        out["records"].append(dict(files=r["files"],size=len(b),sha256_original=sha(b),sha256_modified=sha(y),offset=lo,length=hi-lo,changed_bytes=sum(c!=0 for c in d),xor_zlib_base64=enc(d[lo:hi])))
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["iso","dlc"]);p.add_argument("source",type=Path);p.add_argument("base_patch",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--recipe",type=Path,default=Path(__file__).with_name("font_recipe.json"));p.add_argument("--encoder",type=Path,required=True)
    a=p.parse_args();recipe=json.loads(a.recipe.read_text())
    write(a.output,(make_iso if a.mode=="iso" else make_dlc)(a.source,a.base_patch,recipe,a.encoder))
if __name__=="__main__":main()
