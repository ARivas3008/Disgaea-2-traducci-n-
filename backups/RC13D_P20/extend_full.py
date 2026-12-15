#!/usr/bin/env python3
"""Extend a COPY of P19 FULL with six P20 deltas. No game assets included."""
import argparse,pathlib,json,gzip,struct,runpy
R=runpy.run_path(str(pathlib.Path(__file__).with_name("rebuild.py")))
sha=R["sha"]
ROWS=[
(0,5,"4e0abf779fd7bb94b39c85810594ef83dd565635e3093f47c88264d8ad24c52f","358765b1c26b900d6a72db7e4f23a8dced000d4b542235e9c8c32dfd8094f91e"),
(5,9,"ca9f592bd642c3e34964006b41fbb9bce99f28618f335236ef7f109d7909e323","980936e321a3c1c333a39c0f75c2fb5d83b4ad9dea02b674c3712e215a24cebb"),
(9,13,"c1ccbfd29e2925efc7d6c8ca92363700a444b2c653849021ef079115a6772b6c","0422ffed0d212463aeed8ca4b6ba5fc12495803db8760bad5d7f3eb06b9c77cd"),
(13,17,"bec50b2b55724ac18448279050a964430ee40e90fe366d2a49c6395f8ca36979","f17bfeb958a1c52b782731273b30866015e15f2109127e5fb4a64d0da50a2b36"),
(17,18,"ee050600c3139841f5e415e0ef7931e1c0aa5cccabb5b9df40aba6d3a86f7cdc","411e4ea3c4bab6006205c488d3f74ca93a10546f780eea508a8d6b73c12c6f8b")]
def anchored_delta(old,new,step=32):
    anchors={}
    for i in range(0,len(old)-step+1,step):
        anchors.setdefault(old[i:i+step],i)
    out=bytearray(b"D2DP1\0");i=literal=0
    while i+step<=len(new):
        a=anchors.get(new[i:i+step])
        if a is None:i+=1;continue
        back=0
        while i-back>literal and a-back>0 and old[a-back-1]==new[i-back-1]:back+=1
        start=i-back;src=a-back;j=i+step;oldj=a+step
        while j+4096<=len(new) and oldj+4096<=len(old) and new[j:j+4096]==old[oldj:oldj+4096]:j+=4096;oldj+=4096
        while j<len(new) and oldj<len(old) and new[j]==old[oldj]:j+=1;oldj+=1
        if start>literal:out+=b"\2"+struct.pack("<I",start-literal)+new[literal:start]
        out+=b"\1"+struct.pack("<QI",src,j-start);literal=i=j
    if literal<len(new):out+=b"\2"+struct.pack("<I",len(new)-literal)+new[literal:]
    out+=b"\0"
    return gzip.compress(out,mtime=0)
def check_delta(old,packed):
    d=gzip.decompress(packed);assert d[:6]==b"D2DP1\0";i=6;o=bytearray()
    while True:
        op=d[i];i+=1
        if op==0:assert i==len(d);return bytes(o)
        if op==1:
            a,n=struct.unpack_from("<QI",d,i);i+=12;assert a+n<=len(old);o+=old[a:a+n]
        elif op==2:
            n=struct.unpack_from("<I",d,i)[0];i+=4;o+=d[i:i+n];i+=n
        else:raise ValueError(op)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("patcher","p19_iso","p19_dlc","compressor"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args();root=a.patcher;assets=root/"assets"
    mf=assets/"manifest.json";m=json.loads(mf.read_text())
    assert len(list(assets.iterdir()))==96 and len(m["stages"])==24 and m["target_sha"]==R["P19"]
    legacy=json.loads((assets/"dlc_manifest.json").read_text())["legacy_assets"]
    assert len(legacy)==73 and all(sha((assets/k).read_bytes())==v for k,v in legacy.items())
    assert R["file_sha"](a.p19_iso)==R["P19"]
    with a.p19_iso.open("rb") as f:f.seek(R["START_OFFSET"]);old=f.read(4957703)
    new=R["replace_start"](old,a.compressor)
    assert len(new)==4963019 and sha(new)=="2e4a8ba4f50a606e3c1d17c5951a56f115c9c28c0696791fda31a27ce50f653d"
    d=anchored_delta(old,new);assert check_delta(old,d)==new
    additions={"p20_start.d2p.gz":d}
    m["stages"].append(dict(name="P20 experimental carteles",sha=R["P20"],rows=[dict(name="START_JP.LZS",offset=R["START_OFFSET"],source_bytes=len(old),target_bytes=len(new),source_sha256=sha(old),target_sha256=sha(new),delta="p20_start.d2p.gz",delta_sha256=sha(d),size_offset=R["SIZE_OFFSET"],source_size_value=len(old),size_value=len(new))]))
    m["target_sha"]=R["P20"]
    rows=[]
    for first,last,before,after in ROWS:
        old=(a.p19_dlc/f"DL_JP_{first:02}.EDAT").read_bytes()
        assert sha(old)==before
        for i in range(first,last):assert sha((a.p19_dlc/f"DL_JP_{i:02}.EDAT").read_bytes())==before
        new=R["patch_edat"](old,a.compressor);assert sha(new)==after
        d=anchored_delta(old,new);assert check_delta(old,d)==new
        name=f"p20_dlc_{first:02}.d2p.gz";additions[name]=d
        rows.append(dict(first=first,last=last,before=before,after=after,source_size=len(old),target_size=len(new),delta=name,delta_sha=sha(d)))
    additions["banner_p20_dlc.json"]=json.dumps(rows,indent=2).encode()
    f=root/"dlc.go";s=f.read_text()
    assert s.count("func bannerDLCManifest()")==1 and "banners20" not in s
    s=s.replace('func bannerDLCManifest()','func bannerDLCManifest(name string)').replace('assets.ReadFile("assets/banner_dlc.json")','assets.ReadFile("assets/"+name)').replace('banners,e:=bannerDLCManifest();if e!=nil{return e}','banners,e:=bannerDLCManifest("banner_dlc.json");if e!=nil{return e}\n banners20,e:=bannerDLCManifest("banner_p20_dlc.json");if e!=nil{return e}').replace('out,e=patchBannerDLC(out,banners[j],v.First,v.Last);if e!=nil{return e}','out,e=patchBannerDLC(out,banners[j],v.First,v.Last);if e!=nil{return e}\n  out,e=patchBannerDLC(out,banners20[j],v.First,v.Last);if e!=nil{return e}').replace('18 DLC P14 + carteles P19','18 DLC P14 + carteles P20')
    assert "out,e=patchBannerDLC(out,banners20" in s
    win=root/"main_windows.go";w=win.read_text().replace("P19","P20")
    assert all(not (assets/k).exists() for k in additions)
    for k,v in additions.items():(assets/k).write_bytes(v)
    mf.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")))
    f.write_text(s);win.write_text(w)
    assert len(list(assets.iterdir()))==103
    print("P20 FULL resources prepared; verify exact ISO and DLC SHA.")
if __name__=="__main__":main()
