#!/usr/bin/env python3
"""V93-S02: native-compatible LZS, preserved source, full static system + FontB."""
import argparse, hashlib, importlib.util, json, shutil, struct, subprocess, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"v93_s01"
if not OLD.exists(): OLD=HERE/"s01"
spec=importlib.util.spec_from_file_location("s01",OLD/"apply_system.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def guard(s):
    i=16;p=0;key=s[12];copies=0
    while i<len(s):
        b=s[i];i+=1
        if b!=key:p+=1;continue
        d=s[i];i+=1
        if d==key:p+=1;continue
        l=s[i];i+=1;d-=d>key
        assert 0<l<=d<=254 and d<=p
        p+=l;copies+=1
    assert p==struct.unpack_from("<I",s,4)[0]
    return copies
def relocate(src,dst,entry,new,rows):
    name,old_lba,old_size,pos=entry;length=src.stat().st_size
    assert length%32768==0
    with src.open("rb") as f:
        f.seek(16*2048);pvd=f.read(2048);terminator=f.read(2048)
    assert pvd[:7]==b"\x01CD001\x01" and terminator[:7]==b"\xffCD001\x01"
    assert struct.unpack_from("<I",pvd,80)[0]==struct.unpack_from(">I",pvd,84)[0]==length//2048
    shutil.copyfile(src,dst);lba=length//2048
    with dst.open("r+b") as f:
        f.seek(length);f.write(new);f.write(b"\0"*(-len(new)%32768));end=f.tell()//2048
        f.seek(pos+2);f.write(struct.pack("<I",lba)+struct.pack(">I",lba)+struct.pack("<I",len(new))+struct.pack(">I",len(new)))
        f.seek(16*2048+80);f.write(struct.pack("<I",end)+struct.pack(">I",end))
    assert m.iso_members(dst)==[(n,lba if n==name else l,len(new) if n==name else sz,pp) for n,l,sz,pp in rows]
    with dst.open("rb") as f:
        f.seek(lba*2048);assert f.read(len(new))==new
    h=hashlib.sha256();cursor=0
    with dst.open("rb") as f,src.open("rb") as g:
        for lo,hi in sorted([(pos+2,pos+18),(16*2048+80,16*2048+88)]):
            while cursor<lo:
                b=f.read(min(4<<20,lo-cursor));assert b;h.update(b);cursor+=len(b)
            g.seek(lo);h.update(g.read(hi-lo));f.seek(hi);cursor=hi
        while cursor<length:
            b=f.read(min(4<<20,length-cursor));assert b;h.update(b);cursor+=len(b)
    assert h.hexdigest()==m.ISO_SHA
    return {"sha256":m.file_sha(dst),"original_size":length,"size":dst.stat().st_size,"original_lba":old_lba,"new_lba":lba,"reverse_with_original":True}
def main():
    if not __debug__:raise RuntimeError("Do not use -O")
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("iso",type=Path);ap.add_argument("dlc",type=Path);ap.add_argument("out",type=Path)
    ap.add_argument("--fixed-only",action="store_true")
    a=ap.parse_args();assert not a.out.exists() and m.file_sha(a.iso)==m.ISO_SHA
    pb=(a.dlc/"PARAM.PBP").read_bytes();assert m.sha(pb)==m.PBP_SHA
    pp=(OLD/"system_plan.json").read_bytes();assert m.sha(pp)==m.PLAN_SHA
    plan=json.loads(pp);recipe=json.loads((OLD/"font_recipe.json").read_text())
    s,entry,rows=m.extract_iso(a.iso);base=m.assets(m.decode(s))
    a.out.mkdir();d=a.out/"DLC";d.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/"compress";subprocess.run(["g++","-O3","-std=c++17",str(HERE/"compress.cpp"),"-o",str(exe)],check=True)
        def patch(ss):
            guard(ss);assert m.encode(ss,m.decode(ss),exe)==ss
            z,q=m.patch(ss,base,plan,recipe,exe,not a.fixed_only)
            guard(z);q["original_recompression_exact"]=True;q["native_no_overlap"]=True
            return z,q
        z,qa=patch(s);(a.out/"START_JP.LZS").write_bytes(z)
        def one(v):
            lo,hi,hs,he,*_=v;names=[f"DL_JP_{i:02d}.EDAT" for i in range(lo,hi)]
            originals=[(a.dlc/n).read_bytes() for n in names];b=originals[0]
            assert all(x==b and m.sha(x)==he for x in originals)
            _,o,size,_=m.edat_entries(b)["start_jp.lzs"];ss=b[o:o+size];assert m.sha(ss)==hs
            zz,q=patch(ss);new=m.edat_replace(b,zz)
            for n in names:(d/n).write_bytes(new)
            return {**q,"files":names,"original_edat_sha256":he,"patched_edat_sha256":m.sha(new)}
        with ThreadPoolExecutor(max_workers=3) as pool:dlc=list(pool.map(one,m.VARIANTS))
    (d/"PARAM.PBP").write_bytes(pb)
    iso=relocate(a.iso,a.out/"V93_S02_TEST.iso",entry,z,rows)
    report={"version":"V93-S02","mode":"fixed_only" if a.fixed_only else "full_system","base":qa,"iso":iso,"dlc_variants":dlc,"param_pbp_sha256":m.sha(pb),"engine_certification":"partial: title and settings tested separately; other screens and DLC pending"}
    (a.out/"QA.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"iso":iso,"start":qa["patched_start_sha256"]},indent=2))
if __name__=="__main__":main()
