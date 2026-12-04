#!/usr/bin/env python3
"""V92-P02: guarded native fixed-field reinsertion into the original JP START."""
import argparse, json, sys, struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"rom_hacking/v92_p01"))
sys.path.insert(0,str(ROOT/"rom_hacking/start_jp"))
from compile_master import Codec, read_pinned, MASTER, MASTER_SHA, FONT, FONT_SHA, sha, require
import start_jp_tool as st

# count, stride, (relative offset, conservative slot width), verified original SHA256
SPECS={
 "HABIT.dat":(125,64,[(0,32)],"a896ec837bdf69ea42556f20c8d7ee0d9bb407d13c8b71dabf3611fb0822a1dd"),
 "char.dat":(500,246,[(0,23),(23,23)],"ddaac2d49c254c26d699ebcacdd7f2305884bb63a38de7b55918e125f5066bf9"),
 "charhelp.dat":(163,152,[(0,50),(50,50),(100,50)],"1840c213304905e0da1d93374c66d4b4e433eced8cf0f4b41a30688bfb69f05a"),
 "dungeon.dat":(218,80,[(0,21)],"8d33971bf4db3746b3dba5ed0588f5fd5ed48a70781d62398ea0f674f2f659b7"),
 "magic.dat":(372,112,[(10,23),(33,55)],"ef16b5eaae6b4a9b73da2f24d349aacdf7b2b091dfc6623076a05beda342c96c"),
 "mitem.dat":(608,120,[(0,21),(21,57)],"ef10006abb9acfdc8038259089938c5a4e89fc4e6086fdd5efbf3e978b7e0f1b"),
 "music.dat":(86,104,[(16,24),(40,51)],"9f3881491b47c5281f8facff71f53b7f0b07dd39f68eece2cb87e19c74c6025d")
}

def patch_table(name,original,entries,codec):
    count,stride,fields,digest=SPECS[name]
    require(sha(original)==digest,"Unexpected resource: "+name)
    require(struct.unpack_from("<II",original)==(count,count),"Header: "+name)
    require(len(original) in (8+count*stride,16+count*stride),"Size: "+name)
    slots={}
    for i in range(count):
        for field,(rel,width) in enumerate(fields):
            o=8+i*stride+rel
            require(rel+width<=stride,"Slot outside record")
            b,sep,pad=original[o:o+width].partition(b"\0")
            require(sep and not any(pad),"Invalid original field padding")
            if b: slots[i,field]=(o,width,b)
    require(len(slots)==len(entries),"Inventory coverage: "+name)
    out=bytearray(original);allowed=bytearray(len(original));seen=set()
    report={"records":len(entries),"written":0,"identical":0,"blocked":[]}
    for r in entries:
        record,field,offset,jp,es,*_=r
        key=int(record),int(field)
        require(key not in seen and key in slots,"Unexpected key")
        seen.add(key)
        o,w,b=slots[key]
        require(int(offset,16)==o and b.decode("cp932","strict")==jp,"Original mismatch "+repr(key))
        x=codec.encode(es)
        require(codec.decode(x)==es,"Encoding roundtrip")
        if len(x)>=w or b"\0" in x or b"\n" in x:
            report["blocked"].append({"record":key[0],"field":key[1],"offset":hex(o),"bytes":len(x),"capacity":w-1,"text_es":es})
            continue
        candidate=x.ljust(w,b"\0")
        if candidate==original[o:o+w]:report["identical"]+=1
        else:
            out[o:o+w]=candidate;allowed[o:o+w]=b"\1"*w
            report["written"]+=1
        require(codec.decode(bytes(out[o:o+w]).split(b"\0",1)[0])==es,"Native reread failed")
    require(seen==set(slots),"Missing keys")
    require(all(a==b or c for a,b,c in zip(original,out,allowed)),"Non-text data changed")
    report["original_sha256"]=sha(original)
    report["patched_sha256"]=sha(out)
    return bytes(out),report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--font-dec",type=Path,help="Verified V91-P01 decompressed START; omit for static test only")
    p.add_argument("--table",choices=list(SPECS),action="append")
    p.add_argument("--allow-partial",action="store_true")
    a=p.parse_args()
    require(not a.output.exists(),"Output must be a new path")
    m=read_pinned(MASTER,MASTER_SHA);codec=Codec(read_pinned(FONT,FONT_SHA))
    s=a.original.read_bytes()
    require(sha(s)=="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18","Wrong original")
    raw=st.decode(s);idx=st.index(raw);out=bytearray(raw)
    font_assets={"fontB.fnt","fontB.ftd","FontB0001.txp"}
    if a.font_dec:
        f=a.font_dec.read_bytes()
        require(sha(f)=="118986675c6d5a3e5d75e408a88beea449915d5b5fafb647352596cf64db722b","Wrong font image")
        require(st.index(f)==idx,"Font layout changed")
        require({k for k,(l,h) in idx.items() if raw[l:h]!=f[l:h]}==font_assets,"Unexpected font change")
        out[:]=f
    groups={g["resource"]:g["entries"] for g in m["system"]}
    selected=set(a.table or SPECS);report={"version":"V92-P02","scope":"base START, selected fixed-width tables only","font_applied":bool(a.font_dec),"tables":{},"runtime_certified":False}
    for n in sorted(selected):
        l,h=idx[n]
        b,t=patch_table(n,raw[l:h],groups["base/"+n],codec)
        out[l:h]=b;report["tables"][n]=t
    blocked=sum(len(t["blocked"]) for t in report["tables"].values())
    report["written"]=sum(t["written"] for t in report["tables"].values())
    report["identical"]=sum(t["identical"] for t in report["tables"].values())
    report["blocked_count"]=blocked
    report["unprocessed_inventory_records"]=7812-sum(t["records"] for t in report["tables"].values())
    changed={k for k,(l,h) in idx.items() if raw[l:h]!=out[l:h]}
    require(changed<=selected|(font_assets if a.font_dec else set()),"Unexpected archive change")
    report["changed_assets"]=sorted(changed)
    # This stage is intrinsically partial even if its selected slots all fit.
    # Do not accidentally label a partial START as a release.
    report["release_ready"]=False
    reportpath=a.output.with_suffix(a.output.suffix+".json")
    require(not reportpath.exists() and reportpath.resolve()!=a.original.resolve(),"Report path conflict")
    if a.allow_partial:
        packed=st.encode_like(s,raw,bytes(out))
        require(st.decode(packed)==out,"LZS verification")
        report["output_sha256"]=sha(packed);report["lzs_roundtrip"]=True
        a.output.write_bytes(packed)
    reportpath.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in report.items() if k!="tables"},indent=2))
    if not a.allow_partial:print("Audit only; no START generated. --allow-partial creates a non-release test.")
if __name__=="__main__":main()
