#!/usr/bin/env python3
"""V92-P01: reversible editorial binary, plus guarded native HABIT probe.
Python 3.10+. No ROM, font or EDAT distribution. No inferred native commands.
"""
import argparse, hashlib, json, struct, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
MASTER=ROOT/"script/master/GAME_SCRIPT_MASTER.json"
FONT=ROOT/"tools/font/v91_p01/glyph_manifest.json"
MASTER_SHA="95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45"
FONT_SHA="ac362f9d87776a396232e7e620308655dc6277c1"
MAGIC=b"D2ESB001"
def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def gitsha(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read_pinned(path,expected):
    b=path.read_bytes()
    require(gitsha(b)==expected,"Source blob mismatch: "+str(path))
    return json.loads(b)
class Codec:
    def __init__(self,manifest):
        self.custom={r["character"]:bytes.fromhex(r["cp932_hex"]) for r in manifest["rows"]}
        require(len(self.custom)==31,"Unexpected glyph count")
        # CP932 encodes U+2212 as 817C, but decodes it as U+FF0D.
        # Within this pinned ES inventory only U+2212 occurs.
        self.custom["−"]=bytes.fromhex("817C")
        self.inverse={b:c for c,b in self.custom.items()}
        require(len(self.inverse)==len(self.custom),"Duplicate code")
    def encode(self,s):
        result=bytearray()
        for c in s:
            require(ord(c)>=32 or c=="\n","Unsupported control character")
            b=self.custom[c] if c in self.custom else c.encode("cp932","strict")
            require(self.decode(b)==c,"Ambiguous encoding for "+repr(c))
            result.extend(b)
        return bytes(result)
    def decode(self,b):
        out=[];i=0
        while i<len(b):
            x=b[i];n=2 if 0x81<=x<=0x9F or 0xE0<=x<=0xFC else 1
            require(i+n<=len(b),"Truncated character")
            part=b[i:i+n];i+=n
            c=self.inverse[part] if part in self.inverse else part.decode("cp932","strict")
            require(len(c)==1 and (ord(c)>=32 or c=="\n"),"Invalid text byte")
            out.append(c)
        return "".join(out)
def rows(master):
    require(master["schema"]=="disgaea2.game-script-master/1-compact","Unknown schema")
    require(master["narrative_columns"]==["event_id","resource","record","offset","variant_jp","variant_es","text_jp","text_es"],"Narrative schema")
    require(master["system_columns"]==["record","field","offset","text_jp","text_es","source_status","source_index","source_line"],"System schema")
    a=[(1,("N",s["id"],*r[:4]),r[7]) for s in master["narrative"]["sections"] for r in s["entries"]]
    b=[(2,("S",g["resource"],*r[:3]),r[4]) for g in master["system"] for r in g["entries"]]
    require(len(a)==1704 and len(b)==6108 and len({k for _,k,_ in a+b})==7812,"Inventory mismatch")
    return a+b
def compile_text(master,codec):
    rr=rows(master)
    out=bytearray(MAGIC+struct.pack("<I",len(rr))+b"\0"*(12*len(rr)))
    for i,(kind,key,t) in enumerate(rr):
        p=codec.encode(t)
        require(codec.decode(p)==t,"Roundtrip "+repr(key))
        struct.pack_into("<III",out,12+i*12,kind,len(out),len(p))
        out.extend(p)
    return bytes(out)
def unpack(binary,master,codec):
    rr=rows(master)
    require(len(binary)>=12 and binary[:8]==MAGIC,"Bad magic")
    count=struct.unpack_from("<I",binary,8)[0]
    require(count==len(rr) and len(binary)>=12+12*count,"Bad index")
    cursor=12+12*count
    for i,(kind,key,expected) in enumerate(rr):
        k,p,n=struct.unpack_from("<III",binary,12+12*i)
        require(k==kind and p==cursor and p+n<=len(binary),"Invalid record index "+str(i))
        t=codec.decode(binary[p:p+n])
        require(t==expected,"Text mismatch "+repr(key))
        yield {"kind":kind,"key":key,"text_es":t}
        cursor+=n
    require(cursor==len(binary),"Trailing bytes")
def native_probe(master,codec,original,font_dec,allow_partial):
    sys.path.insert(0,str(ROOT/"rom_hacking/start_jp"))
    import start_jp_tool as st
    require(sha(original)=="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18","Unexpected base START")
    raw=st.decode(original)
    require(sha(raw)=="0b56c023a10daab416adcc0e09f7a9ef65f82aab751df1c4d119cc590d1d3d4a","Unexpected decompressed START")
    require(sha(font_dec)=="118986675c6d5a3e5d75e408a88beea449915d5b5fafb647352596cf64db722b","Unexpected patched font")
    idx=st.index(raw)
    require(st.index(font_dec)==idx,"Font archive layout changed")
    allowed={"fontB.fnt","fontB.ftd","FontB0001.txp"}
    require({k for k,(p,e) in idx.items() if raw[p:e]!=font_dec[p:e]}==allowed,"Unexpected font differences")
    p,e=idx["HABIT.dat"];old=raw[p:e];new=bytearray(old)
    rr=next(g["entries"] for g in master["system"] if g["resource"]=="base/HABIT.dat")
    require(len(rr)==125 and len(old)==8016 and struct.unpack_from("<II",old)==(125,125),"HABIT header")
    changed=[];blocked=[]
    for i,r in enumerate(rr):
        record,field,offset,jp,es,*_=r
        off=8+64*i
        require(int(record)==i and field=="0" and int(offset,16)==off,"HABIT key")
        fieldbytes=old[off:off+32]
        a,sep,pad=fieldbytes.partition(b"\0")
        require(sep and not any(pad) and a==jp.encode("cp932"),"HABIT original mismatch "+record)
        encoded=codec.encode(es)
        if len(encoded)>=32:
            blocked.append({"record":i,"bytes":len(encoded),"capacity_without_nul":31,"text_es":es})
            continue
        require(b"\0" not in encoded and b"\n" not in encoded,"Unexpected control")
        new[off:off+32]=encoded.ljust(32,b"\0")
        require(codec.decode(new[off:off+32].split(b"\0",1)[0])==es,"HABIT verification")
        changed.append(i)
    require(new[:8]==old[:8] and new[-8:]==old[-8:],"HABIT envelope changed")
    require(all(new[40+64*i:72+64*i]==old[40+64*i:72+64*i] for i in range(125)),"HABIT nontext changed")
    for r in blocked:
        i=r["record"];off=8+64*i
        require(new[off:off+32]==old[off:off+32],"Blocked record modified")
    patched=bytearray(font_dec);patched[p:e]=new
    packed=st.encode_like(original,raw,bytes(patched))
    require(st.decode(packed)==patched,"Native LZS roundtrip")
    changed_assets=[k for k,(p,e) in idx.items() if raw[p:e]!=patched[p:e]]
    require(set(changed_assets)==allowed|{"HABIT.dat"},"Unexpected assets changed")
    report={"version":"V92-P01","scope":"base START only; partial native probe","source_start_sha256":sha(original),"source_decoded_sha256":sha(raw),"font_decoded_sha256":sha(font_dec),"habit_original_sha256":sha(old),"habit_patched_sha256":sha(new),"native_records_verified":len(rr),"native_records_written":len(changed),"blocked":blocked,"changed_assets":changed_assets,"unchanged_assets":len(idx)-len(changed_assets),"output_decoded_sha256":sha(patched),"output_compressed_sha256":sha(packed),"output_compressed_bytes":len(packed),"lzs_roundtrip":True,"runtime_certified":False}
    return (packed if allow_partial or not blocked else None),report
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--master",type=Path,default=MASTER);p.add_argument("--font-manifest",type=Path,default=FONT)
    sub=p.add_subparsers(dest="cmd",required=True)
    c=sub.add_parser("compile");c.add_argument("output",type=Path)
    c=sub.add_parser("verify");c.add_argument("binary",type=Path);c.add_argument("--decoded",type=Path)
    c=sub.add_parser("native-probe");c.add_argument("original_start",type=Path);c.add_argument("font_dec",type=Path);c.add_argument("output",type=Path);c.add_argument("--allow-partial",action="store_true")
    a=p.parse_args();m=read_pinned(a.master,MASTER_SHA);codec=Codec(read_pinned(a.font_manifest,FONT_SHA))
    if a.cmd=="compile":
        b=compile_text(m,codec);require(len(list(unpack(b,m,codec)))==7812,"Verification failed")
        a.output.write_bytes(b);print(json.dumps({"records":7812,"bytes":len(b),"git_blob":gitsha(b),"sha256":sha(b)},indent=2))
    elif a.cmd=="verify":
        rr=list(unpack(a.binary.read_bytes(),m,codec))
        if a.decoded:a.decoded.write_text(json.dumps(rr,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        print("7812 exact roundtrips")
    else:
        require(a.output.resolve()!=a.original_start.resolve() and a.output.resolve()!=a.font_dec.resolve(),"Refusing source overwrite")
        b,report=native_probe(m,codec,a.original_start.read_bytes(),a.font_dec.read_bytes(),a.allow_partial)
        reportpath=a.output.with_suffix(a.output.suffix+".json")
        require(reportpath.resolve() not in {a.original_start.resolve(),a.font_dec.resolve()},"Refusing source overwrite")
        reportpath.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        if b is None:raise SystemExit("Blocked native entries; report written, no START written. Use --allow-partial for the experimental probe.")
        a.output.write_bytes(b);print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
