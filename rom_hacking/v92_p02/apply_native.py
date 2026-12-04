#!/usr/bin/env python3
"""Guarded V92-P02 native START reconstruction. Requires the pinned master.
No field truncation. Variable DAT structure verified statically, not in engine."""
import argparse, hashlib, json, re, struct, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"rom_hacking/v92_p01"))
sys.path.insert(0,str(ROOT/"rom_hacking/start_jp"))
import compile_master as cm
import start_jp_tool as st
HERE=Path(__file__).resolve().parent
def req(v,m):
    if not v: raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def fnv(s):
    h=2166136261
    for c in s:h=((h^ord(c))*16777619)&0xffffffff
    return f"{h:08x}"
def variable_rebuild(header,strings):
    b=header+b"".join(s+b"\0\0" for s in strings)
    return b+b"\0"*(-len(b)%16)
def rebuild(raw, replacements):
    ix=st.index(raw); n=len(ix); head=bytearray(raw[:16+32*n]); body=bytearray()
    for i,(name,(p,e)) in enumerate(ix.items()):
        body.extend(replacements.get(name,raw[p:e]))
        struct.pack_into("<I",head,16+32*i,len(body))
    out=bytes(head+body)
    req(st.assets(out)=={name:replacements.get(name,raw[p:e]) for name,(p,e) in ix.items()},"Archive roundtrip")
    return out
def literal_lzs(original,raw):
    # Valid literal-only LZS, intentionally not size-optimized; not ISO-ready.
    marker=original[12]
    head=bytearray(original[:16]);body=raw.replace(bytes([marker]),bytes([marker,marker]))
    struct.pack_into("<II",head,4,len(raw),len(body)+12)
    b=bytes(head)+body
    req(st.decode(b)==raw,"LZS roundtrip")
    return b
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original_start",type=Path);ap.add_argument("output",type=Path)
    ap.add_argument("--font-dec",type=Path,required=True)
    ap.add_argument("--allow-partial",action="store_true")
    a=ap.parse_args()
    m=cm.read_pinned(cm.MASTER,cm.MASTER_SHA);codec=cm.Codec(cm.read_pinned(cm.FONT,cm.FONT_SHA))
    plan=cm.read_pinned(HERE/"PATCH_PLAN.json","7b2daa644b2e5667c4baf9a97fec295e23b54eb4")
    req(plan["source_master_blob"]==cm.MASTER_SHA and plan["source_font_blob"]==cm.FONT_SHA,"Plan source mismatch")
    original=a.original_start.read_bytes();req(sha(original)==plan["source_start_sha256"],"Wrong START revision")
    raw=st.decode(original);font=a.font_dec.read_bytes();ix=st.index(raw)
    req(sha(raw)=="0b56c023a10daab416adcc0e09f7a9ef65f82aab751df1c4d119cc590d1d3d4a","Wrong decoded START")
    req(sha(font)=="118986675c6d5a3e5d75e408a88beea449915d5b5fafb647352596cf64db722b" and st.index(font)==ix,"Wrong V91-P01 font")
    assets=st.assets(raw);font_assets=st.assets(font)
    changes={k:v for k,v in font_assets.items() if v!=assets[k]}
    req(set(changes)=={"fontB.fnt","fontB.ftd","FontB0001.txp"},"Unexpected font changes")
    src={g["resource"]:g["entries"] for g in m["system"]}
    report={"version":"V92-P02","source_master_blob":cm.MASTER_SHA,"runtime_certified":False,"fixed":{},"variable":{}}
    for t in plan["fixed"]:
        name=t["name"];old=assets[name];new=bytearray(old)
        req(sha(old)==t["source_sha256"] and struct.unpack_from("<II",old)==(t["count"],)*2,"Unexpected source "+name)
        lookup={(int(r[0]),int(r[1])):r for r in src["base/"+name]};seen=set();allowed=set();fit=identical=0;blocked=[];source_fields=[]
        for record,field,off,cap,h,status in t["rows"]:
            key=(record,field);req(key not in seen and key in lookup,"Key mismatch");seen.add(key)
            start,capacity=t["fields"][field]
            req(off==start+t["stride"]*record and cap==capacity and off+cap<=len(old),"Bad span")
            r=lookup[key];jp,es=r[3:5];req(int(r[2],16)==off,"Offset mismatch")
            original_field=old[off:off+cap];body,sep,pad=original_field.partition(b"\0")
            req(sep and not any(pad) and body==jp.encode("cp932"),"Original field mismatch "+name+str(key))
            source_fields.append("\t".join(r[:4]))
            enc=codec.encode(es);req(enc.hex().upper()==h and codec.decode(enc)==es,"Encoding mismatch")
            expect="identical" if jp==es else "fits" if len(enc)<cap else "overflow"
            req(status==expect,"Plan decision mismatch")
            if status=="overflow":
                blocked.append({"record":record,"field":field,"bytes":len(enc),"capacity":cap-1});continue
            if status=="identical":
                identical+=1;continue
            new[off:off+cap]=enc.ljust(cap,b"\0");allowed.update(range(off,off+cap));fit+=1
            req(codec.decode(new[off:off+cap].split(b"\0",1)[0])==es,"Native field roundtrip")
        req(seen==set(lookup) and fnv("\n".join(source_fields))==t["source_fields_fnv1a"],"Source fields incomplete")
        req(all(x==y or i in allowed for i,(x,y) in enumerate(zip(old,new))),"Nontext changed")
        changes[name]=bytes(new);report["fixed"][name]={"written":fit,"identical":identical,"blocked":blocked,"sha256":sha(new)}
    t=plan["variable"][0];name=t["name"];old=assets[name]
    req(sha(old)==t["source_sha256"] and struct.unpack_from("<II",old)==(t["count"],)*2,"Wrong variable table")
    native=list(re.finditer(b"[^\x00]+",old[8:]));rr=src["base/"+name]
    req(len(native)==len(rr)==len(t["rows"])==1105,"Variable count")
    req(variable_rebuild(old[:8],[x.group() for x in native])==old,"Original structure roundtrip")
    payload=[]
    for i,(x,r,pr) in enumerate(zip(native,rr,t["rows"])):
        req(pr[0]==i==int(r[0]) and r[1]=="0" and pr[1]==int(r[2],16)==8+x.start(),"Variable offset")
        req(x.group()==r[3].encode("cp932"),"Original variable text")
        enc=codec.encode(r[4]);req(enc.hex().upper()==pr[2] and codec.decode(enc)==r[4],"Variable encoding");payload.append(enc)
    new=variable_rebuild(old[:8],payload)
    req(len(new)==t["output_size"] and cm.gitsha(new)=="2fc4c2ae83471a660398d71f26a18c2698ce2a8f","Variable artifact mismatch")
    req([codec.decode(x.group()) for x in re.finditer(b"[^\x00]+",new[8:])]==[r[4] for r in rr],"Variable roundtrip")
    changes[name]=new;report["variable"]={"name":name,"records":len(rr),"sha256":sha(new),"bytes":len(new)}
    out=rebuild(raw,changes)
    packed=literal_lzs(original,out)
    report["archive"]={"decoded_sha256":sha(out),"packed_sha256":sha(packed),"decoded_bytes":len(out),"packed_bytes":len(packed),"changed_assets":sorted(k for k,v in changes.items() if assets[k]!=v),"runtime_certified":False,"compression":"literal-only"}
    report["blocked_total"]=sum(len(v["blocked"]) for v in report["fixed"].values())
    report["unprocessed_inventory"]=2801
    req(a.output.resolve() not in {a.original_start.resolve(),a.font_dec.resolve()},"Source overwrite")
    rp=a.output.with_suffix(a.output.suffix+".json");req(rp.resolve() not in {a.original_start.resolve(),a.font_dec.resolve()},"Report overwrite")
    rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    if not a.allow_partial:raise SystemExit("Partial translation; report written, no START written. Use --allow-partial for testing only.")
    a.output.write_bytes(packed);print(json.dumps(report["archive"],indent=2))
if __name__=="__main__":main()
