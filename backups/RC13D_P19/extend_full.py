#!/usr/bin/env python3
"""Extend a copy of the P18A FULL source tree with native P19 deltas."""
import argparse, pathlib, json, gzip, struct, runpy
R=runpy.run_path(str(pathlib.Path(__file__).with_name("rebuild.py")))
sha=R["sha"]
BASE=R["P18A"];TARGET=R["P19"]
ROWS=[
(0,5,"b4738a9a207d37552c70e11a6f891e63a6e084d030fb2b3c76e95a93e421eecc","4e0abf779fd7bb94b39c85810594ef83dd565635e3093f47c88264d8ad24c52f"),
(5,9,"7b1515ae39c7c847a75c5b0da6255d0d7913f6a29034cd261eb6f192557bffbe","ca9f592bd642c3e34964006b41fbb9bce99f28618f335236ef7f109d7909e323"),
(9,13,"e6d29cf68bbb5b93d167c183846a850035c78b7d58c70759b2e0537b0cb0bb0d","c1ccbfd29e2925efc7d6c8ca92363700a444b2c653849021ef079115a6772b6c"),
(13,17,"4f2aa238f8e065199cca880fef89a194f3921431f6784d0d27a6e10e109894b1","bec50b2b55724ac18448279050a964430ee40e90fe366d2a49c6395f8ca36979"),
(17,18,"2a36ebf850cd13256076ebb39160132bd4af70c6728ac9e233241703250d139b","ee050600c3139841f5e415e0ef7931e1c0aa5cccabb5b9df40aba6d3a86f7cdc")]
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
GO_ADD="""type BannerDLC struct {
 First int @json:"first"@; Last int @json:"last"@; Before string @json:"before"@; After string @json:"after"@; SourceSize int64 @json:"source_size"@; TargetSize int64 @json:"target_size"@; Delta string @json:"delta"@; DeltaSHA string @json:"delta_sha"@
}
func bannerDLCManifest()([]BannerDLC,error){
 var rows []BannerDLC
 b,e:=assets.ReadFile("assets/banner_dlc.json");if e!=nil{return nil,e};if e=json.Unmarshal(b,&rows);e!=nil{return nil,e};if len(rows)!=5{return nil,fmt.Errorf("Plan P19 incompleto")};return rows,nil
}
func patchBannerDLC(out []byte,v BannerDLC,first,last int)([]byte,error){
 if v.First!=first||v.Last!=last||int64(len(out))!=v.SourceSize||hash(out)!=v.Before{return nil,fmt.Errorf("Entrada DLC P19 incorrecta")}
 b,e:=deltaBytes(out,v.Delta,v.DeltaSHA,v.TargetSize);if e!=nil{return nil,e}
 if int64(len(b))!=v.TargetSize||hash(b)!=v.After{return nil,fmt.Errorf("Salida DLC P19 incorrecta")};return b,nil
}
""".replace("@",chr(96))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("patcher","p18a_iso","p14_dlc","compressor"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args();root=a.patcher;assets=root/"assets"
    mf=assets/"manifest.json";m=json.loads(mf.read_text())
    assert len(list(assets.iterdir()))==89 and len(m["stages"])==23 and m["target_sha"]==BASE
    legacy=json.loads((assets/"dlc_manifest.json").read_text())["legacy_assets"]
    assert len(legacy)==73 and all(sha((assets/k).read_bytes())==v for k,v in legacy.items())
    assert R["file_sha"](a.p18a_iso)==BASE
    with a.p18a_iso.open("rb") as f:f.seek(R["START_OFFSET"]);old=f.read(4954563)
    new=R["replace_start"](old,a.compressor)
    assert len(new)==4957703 and sha(new)=="917fcd96a667c88aab1e3f4227ac85c78ed5a568547ae059f5c1e2fe94d6399e"
    d=anchored_delta(old,new);assert check_delta(old,d)==new
    additions={"p19_start.d2p.gz":d}
    m["stages"].append(dict(name="P19 experimental carteles",sha=TARGET,rows=[dict(name="START_JP.LZS",offset=R["START_OFFSET"],source_bytes=len(old),target_bytes=len(new),source_sha256=sha(old),target_sha256=sha(new),delta="p19_start.d2p.gz",delta_sha256=sha(d),size_offset=R["SIZE_OFFSET"],source_size_value=len(old),size_value=len(new))]))
    m["target_sha"]=TARGET
    rows=[]
    for first,last,before,after in ROWS:
        old=(a.p14_dlc/f"DL_JP_{first:02}.EDAT").read_bytes()
        assert sha(old)==before
        for i in range(first,last):assert sha((a.p14_dlc/f"DL_JP_{i:02}.EDAT").read_bytes())==before
        new=R["patch_edat"](old,a.compressor);assert sha(new)==after
        d=anchored_delta(old,new);assert check_delta(old,d)==new
        name=f"p19_dlc_{first:02}.d2p.gz";additions[name]=d
        rows.append(dict(first=first,last=last,before=before,after=after,source_size=len(old),target_size=len(new),delta=name,delta_sha=sha(d)))
    additions["banner_dlc.json"]=json.dumps(rows,indent=2).encode()
    f=root/"dlc.go";s=f.read_text()
    assert s.count("func installDLC(src,dest string,progress func(string))error{")==1 and "type BannerDLC" not in s
    s=s.replace("func installDLC(src,dest string,progress func(string))error{",GO_ADD+"func installDLC(src,dest string,progress func(string))error{")
    s=s.replace("m,e:=legacyManifest();if e!=nil{return e}","m,e:=legacyManifest();if e!=nil{return e}\n banners,e:=bannerDLCManifest();if e!=nil{return e}")
    s=s.replace('if int64(len(out))!=v.FinalSize||hash(out)!=v.FinalSHA{return fmt.Errorf("DLC final incorrecto")}','if int64(len(out))!=v.FinalSize||hash(out)!=v.FinalSHA{return fmt.Errorf("DLC final incorrecto")}\n  out,e=patchBannerDLC(out,banners[j],v.First,v.Last);if e!=nil{return e}')
    s=s.replace("18 DLC P14 y PARAM.PBP verificados","18 DLC P14 + carteles P19 y PARAM.PBP verificados")
    assert "out,e=patchBannerDLC" in s
    win=root/"main_windows.go";w=win.read_text().replace("P18A","P19").replace("version P14 conservada","P14 + carteles P19").replace("P14 conservado;","P14 + carteles P19;").replace("DLC P14, sin","DLC P14 + carteles P19, sin")
    assert all(not (assets/k).exists() for k in additions)
    for k,v in additions.items():(assets/k).write_bytes(v)
    mf.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")))
    f.write_text(s);win.write_text(w)
    assert len(list(assets.iterdir()))==96
    print("P19 FULL assets ready. gzip byte hashes depend on zlib; verified target hashes remain fixed.")
if __name__=="__main__":main()
