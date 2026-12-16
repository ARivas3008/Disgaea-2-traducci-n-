#!/usr/bin/env python3
"""A11 experimental: migrate A08 banners to five exact P20 DLC variants.
Development only. Does not install, distribute or certify an updated DLC.
"""
import argparse, hashlib, json, os, pathlib, runpy, shutil, struct, subprocess, tempfile
HERE=pathlib.Path(__file__).resolve().parent
P20_BLOCK="de3755ddfcd43705af8252f681def2f4b126720ec47fdf1657a5db47e25b20c3"
A08_BLOCK="e29bfb7fef2f15347c48b7eaa3a03f1c5c6cc3014e7a5184c593d1bfe69ccca2"
JP_START="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"
ROWS=(
(0,5,"358765b1c26b900d6a72db7e4f23a8dced000d4b542235e9c8c32dfd8094f91e"),
(5,9,"980936e321a3c1c333a39c0f75c2fb5d83b4ad9dea02b674c3712e215a24cebb"),
(9,13,"0422ffed0d212463aeed8ca4b6ba5fc12495803db8760bad5d7f3eb06b9c77cd"),
(13,17,"f17bfeb958a1c52b782731273b30866015e15f2109127e5fb4a64d0da50a2b36"),
(17,18,"411e4ea3c4bab6006205c488d3f74ca93a10546f780eea508a8d6b73c12c6f8b"))
def req(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def locate(ed):
    req(len(ed)>=16 and ed[:8]==b"NISPACK\0","NISPACK header")
    n=struct.unpack_from("<I",ed,12)[0]
    req(1<=n<=1000 and 16+44*n<=len(ed),"NISPACK count")
    found=[]
    for i in range(n):
        t=16+44*i
        if ed[t:t+32].split(b"\0",1)[0]==b"start_jp.lzs":
            off,size=struct.unpack_from("<II",ed,t+32)
            found.append((t,off,size))
    req(len(found)==1,"START missing/duplicate")
    t,off,size=found[0]
    req(off>=16+44*n and size>=16 and off+size==len(ed),"START extent")
    return t,off,size
def replace_edat(ed,transform):
    t,off,size=locate(ed)
    new=bytes(transform(ed[off:off+size]))
    req(len(new)>=16 and len(new)<=0xffffffff,"new START length")
    out=bytearray(ed[:off])+new
    struct.pack_into("<I",out,t+36,len(new))
    req(locate(out)==(t,off,len(new)),"new START extent")
    req(out[:t+36]==ed[:t+36] and out[t+40:off]==ed[t+40:off],"prefix altered")
    return bytes(out)
def replace_block(y,new,blocks,before=P20_BLOCK,after=A08_BLOCK):
    a=list(blocks(y))
    matches=[(k,o,b) for k,o,b in a if b[:2]==struct.pack("<H",9001)]
    req(len(matches)==1,"ANM 9001 missing/duplicate")
    k,o,b=matches[0]
    req(sha(b)==before and sha(new)==after,"ANM preimage/target")
    req((len(new)+4)%16==0,"ANM alignment")
    ny=y[:o-4]+struct.pack("<I",len(new)+4)+new+y[o+len(b):]
    z=list(blocks(ny))
    req(len(a)==len(z) and all(x[0]==v[0] and (v[2]==new if x[0]==k else x[2]==v[2]) for x,v in zip(a,z)),"neighbor ANM changed")
    return ny
def migrate_start(s,new,compressor,R):
    raw=R["decode"](s);ms=R["inner"](raw)
    req("anm0000.dat" in ms,"missing animation member")
    ny=replace_block(ms["anm0000.dat"],new,R["blocks"])
    hs=16+32*len(ms);out=bytearray(raw[:hs])
    for i,(name,member) in enumerate(ms.items()):
        out.extend(ny if name=="anm0000.dat" else member)
        struct.pack_into("<I",out,16+32*i,len(out)-hs)
    body=subprocess.run([str(compressor.resolve()),str(s[12])],input=out,stdout=subprocess.PIPE,check=True).stdout
    packed=bytearray(s[:16])+body
    struct.pack_into("<II",packed,4,len(out),len(packed)-4)
    req(R["decode"](packed)==out,"LZS roundtrip")
    nm=R["inner"](out)
    req(nm.keys()==ms.keys() and all(nm[i]==ms[i] for i in ms if i!="anm0000.dat") and nm["anm0000.dat"]==ny,"neighbor START member changed")
    return bytes(packed)
def read_variant(root,first,last,digest):
    old=None
    for i in range(first,last):
        p=root/f"DL_JP_{i:02}.EDAT"
        b=p.read_bytes()
        req(sha(b)==digest,f"wrong P20 input: {p.name}")
        if old is None:old=b
        else:req(b==old,"variant mismatch")
    req(old is not None,"empty variant")
    return old
def build(jp_start,p20_dlc,legacy_manifest,out,compressor):
    from anm9001_fixed_graph import compose
    R=runpy.run_path(str(HERE.parent/"RC13D_P20"/"rebuild.py"))
    D=runpy.run_path(str(HERE.parent/"RC13D_P20"/"extend_full.py"))
    req(__debug__,"assertions required")
    req(not out.exists(),"output exists")
    s=jp_start.read_bytes()
    req(len(s)==5012594 and sha(s)==JP_START,"JP START mismatch")
    native=[b for _,_,b in R["blocks"](R["inner"](R["decode"](s))["anm0000.dat"]) if b[:2]==struct.pack("<H",9001)]
    req(len(native)==1,"JP ANM")
    new=compose(native[0]);req(sha(new)==A08_BLOCK,"A08 block mismatch")
    m=json.loads(legacy_manifest.read_text())
    param=(p20_dlc/"PARAM.PBP").read_bytes()
    req(sha(param)==m["param_sha"],"PARAM.PBP mismatch")
    req([(v["first"],v["last"]) for v in m["variants"]]==[(a,b) for a,b,_ in ROWS],"legacy variant inventory")
    # Validate all 18 inputs before writing any output.
    inputs=[read_variant(p20_dlc,*row) for row in ROWS]
    results=[]
    for (first,last,digest),old in zip(ROWS,inputs):
        target=replace_edat(old,lambda start:migrate_start(start,new,compressor,R))
        delta=D["anchored_delta"](old,target)
        req(D["check_delta"](old,delta)==target,"delta roundtrip")
        name=f"a11_banner_{first:02}.d2p.gz"
        results.append((name,delta,dict(first=first,last=last,before=digest,after=sha(target),source_size=len(old),target_size=len(target),delta=name,delta_sha=sha(delta))))
    # Output only incremental development deltas and manifest. No EDAT/ISO.
    out.mkdir()
    try:
        for name,delta,_ in results:
            with (out/name).open("xb") as f:f.write(delta)
            req(sha((out/name).read_bytes())==sha(delta),"write verification")
        manifest={"scope":"A08 banners only; experimental; not a full patcher","visual_verified":False,"param_sha":sha(param),"variants":[r for _,_,r in results]}
        with (out/"a11_banner_dlc.json").open("x",encoding="utf8") as f:json.dump(manifest,f,indent=2)
    except BaseException:
        shutil.rmtree(out);raise
    print("5 development deltas generated for 18 verified P20 EDAT inputs; visual QA pending")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("jp_start","p20_dlc","legacy_manifest","out","compressor"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args();build(a.jp_start,a.p20_dlc,a.legacy_manifest,a.out,a.compressor)
if __name__=="__main__":main()
