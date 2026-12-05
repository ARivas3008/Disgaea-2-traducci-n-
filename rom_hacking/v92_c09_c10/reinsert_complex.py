#!/usr/bin/env python3
"""V92-C09/C10-r02: guarded complete-record compilation and audit.
Uses the existing V92-P04 pager, V92-P05 rebuilders and pinned V91 codec.
Only the 23 explicitly aligned entries are enabled. No DLC or cumulative write.
"""
import argparse, collections, hashlib, json, re, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p04"))
sys.path.insert(0,str(HERE.parent/"v92_p05"))
import batch_npc as b
import apply_layout as p04
pn,cm,st=b.pn,b.cm,b.st
def req(x,msg):
    if not x: raise ValueError(msg)
def read(n):return json.loads((HERE/n).read_text(encoding="utf8"))
def key(x):return (x["section"],x["event"],x["resource"],x["record"],x["offset"])
def locator(x):return (x["resource"],int(x["record"]),int(x["event"]),int(x["offset"],16))
def records(talks):
    for n,d in talks.items():
        for i in range(struct.unpack_from("<I",d)[0]):
            h,o,body=pn.talk_record(d,i)
            yield (n,i,h[1],o),body
def lines_jp(t):
    return [l for l in t.strip().split("\n") if l and not l.endswith("：")]
ES_LABEL=re.compile(r"^(?:Etna|Rozalin|Adell|Fubuki|Yukimaru|Hanako|Taro|Papá|Rey demonio Zenon|Sistema \[atribución contextual\]|Interlocutor no identificado(?: \(rostro \d+\)| \[probablemente (?:Adell|Rozalin)\])?):\s*")
def lines_es(t):return [s for l in t.strip().split("\n") if l for s in [ES_LABEL.sub("",l)] if s]
def page_bytes(lines):return pn.jp_page(lines)
def layout(text,advance,codec):
    pages=p04.layout(text,272,3,advance)
    req(" ".join(l for pg in pages for l in pg)==text,"Layout text loss")
    req(all(codec.decode(codec.encode(l))==l for pg in pages for l in pg),"Codec loss")
    dst=pn.es_pages(pages,codec)
    actual=[codec.decode(l[1:]) for pg in dst.split(b"\x02") for l in pg.split(b"\0")[:-1]]
    req(" ".join(actual)==text,"Recovery")
    return dst,pages
def span(old,src,term):
    req(old.count(src)==1,"Absent/ambiguous JP span")
    p=old.index(src);end=p+len(src)
    req(old[end:end+len(term)]==term,"Native terminator mismatch")
    return p
def compile_record(old,row,advance,codec):
    spans=[];pages=[];opts=[]
    if row["type"]=="scene":
        for g in row["groups"]:
            src=page_bytes(g["jp"]);req(old.count(src)==1,"Ambiguous source")
            pos=old.index(src);req(old[pos+len(src):pos+len(src)+1] in (b"\x02",b"\x03"),"Unsupported scene terminal")
            dst,pg=layout(g["es"],advance,codec);pages+=pg
            spans.append((pos,src,dst))
    elif row["type"]=="choice":
        jp=row["jp_prompt"]
        req(len(jp) in (1,2,4),"Unknown prompt page split")
        src=b"\x02".join(page_bytes(jp[i:i+2]) for i in range(0,len(jp),2))
        pos=span(old,src,b"\x14\x02")
        dst,pg=layout(row["es_prompt"],advance,codec);pages+=pg
        spans.append((pos,src,dst))
        req(len(row["jp_options"])==len(row["es_options"])==2,"Choice count")
        for i,(j,e) in enumerate(zip(row["jp_options"],row["es_options"])):
            marker=bytes((0x14,2-i))
            src=(b"\x01" if i==0 else b"")+j.encode("cp932")+b"\0"
            req(old.count(marker+src)==1,"Choice exact match")
            p=old.index(marker+src)+2
            req(sum(map(advance,e))<=272,"Choice width")
            dst=(b"\x01" if i==0 else b"")+codec.encode(e)+b"\0"
            req(codec.decode(dst[(1 if i==0 else 0):-1])==e,"Choice recovery")
            opts.append(e);spans.append((p,src,dst))
    else:raise ValueError("Unknown plan type")
    cursor=0;out=bytearray();delta=[]
    for p,src,dst in spans:
        req(p>=cursor and old[p:p+len(src)]==src,"Overlapping or wrong span")
        out.extend(old[cursor:p]);q=len(out);out.extend(dst);cursor=p+len(src)
        delta.append({"original_offset":p,"patched_offset":q,"old_hex":src.hex(),"new_hex":dst.hex()})
    out.extend(old[cursor:]);new=bytes(out);rev=new
    for d in reversed(delta):
        p=d["patched_offset"];src=bytes.fromhex(d["old_hex"]);dst=bytes.fromhex(d["new_hex"])
        req(rev[p:p+len(dst)]==dst,"Reverse span")
        rev=rev[:p]+src+rev[p+len(dst):]
    req(rev==old,"Record reverse")
    return new,delta,pages,opts
def validate_editorial(row,e):
    jp=lines_jp(e[6]);es=lines_es(e[7])
    if row["type"]=="scene":
        req([l for g in row["groups"] for l in g["jp"]]==jp,"Master JP mismatch")
        k=0;turns=[]
        for n in row["groups_per_editorial_turn"]:
            turns.append(" ".join(g["es"] for g in row["groups"][k:k+n]));k+=n
        req(k==len(row["groups"]) and turns==es,"Master ES or speaker mismatch")
    else:
        req(row["jp_prompt"]+row["jp_options"]==jp,"Master JP choice")
        req(row["es_prompt"]==" ".join(es[:-2]) and row["es_options"]==es[-2:],"Master ES choice")
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scriptpack",type=Path);ap.add_argument("start",type=Path)
    ap.add_argument("report",type=Path);ap.add_argument("--output",type=Path)
    ap.add_argument("--audit-only",action="store_true")
    a=ap.parse_args()
    paths=[a.scriptpack.resolve(),a.start.resolve(),a.report.resolve()]+([a.output.resolve()] if a.output else [])
    req(len(paths)==len(set(paths)) and not a.report.exists() and (not a.output or not a.output.exists()),"Use new output paths")
    req(not(a.audit_only and a.output),"Audit cannot write archive")
    pack=a.scriptpack.read_bytes();start=a.start.read_bytes()
    req(b.sha(pack)==b.PACK_SHA and b.sha(start)==b.START_SHA,"Original hashes")
    inv=read("INVENTORY.json");plan=read("PLAN.json")
    req(inv["master_blob"]==plan["master_blob"]==cm.MASTER_SHA,"Master pin")
    targets={key(x):x for x in inv["targets"]};excluded={key(x):x for x in inv["exclusions"]}
    req(len(targets)==210 and len(excluded)==1494 and not(targets.keys()&excluded.keys()),"Ownership")
    talks={n:d for n,d in pn.unpack_pack(pack).items() if re.fullmatch(r"talk\d+_jp\.dat",n)}
    all_talks={**talks,"talk00.dat":st.assets(st.decode(start))["talk00.dat"]}
    native=dict(records(all_talks));copies=collections.defaultdict(list)
    for loc,body in native.items():copies[b.sha(body)].append(loc)
    excl_hash={b.sha(native[locator(x)]) for x in excluded.values() if locator(x) in native}
    audit=[]
    for x in targets.values():
        loc=locator(x);found=loc in native
        audit.append({**x,"key_verified":found,"body_sha256":b.sha(native[loc]) if found else None,"copies":len(copies[b.sha(native[loc])]) if found else None})
    req(sum(x["key_verified"] for x in audit)==186,"Base locator count")
    if a.audit_only:
        a.report.write_text(json.dumps({"audit":audit,"runtime_certified":False},ensure_ascii=False,indent=2)+"\n",encoding="utf8");return
    master=cm.read_pinned(cm.MASTER,cm.MASTER_SHA)
    font=cm.read_pinned(cm.FONT,cm.FONT_SHA);codec=cm.Codec(font);advance=b.metrics(start,font,codec)
    lookup={(s["id"],e[0],e[1],e[2],e[3]):e for s in master["narrative"]["sections"] for e in s["entries"]}
    changes=collections.defaultdict(dict);reverse=collections.defaultdict(dict);report=[]
    req(len(plan["entries"])==23 and len({key(x) for x in plan["entries"]})==23,"Plan count")
    for row in plan["entries"]:
        k=key(row);req(k in targets and k not in excluded,"Outside assigned scope")
        validate_editorial(row,lookup[k])
        loc=locator(row);old=native[loc];h=b.sha(old)
        req(h not in excl_hash,"Shared binary body with another lot")
        new,delta,pages,opts=compile_record(old,row,advance,codec)
        cp=copies[h]
        req(all(n in talks and e==loc[2] for n,i,e,o in cp),"Cross-event or START alias")
        for n,i,e,o in cp:
            req(i not in changes[n],"Overlapping records");changes[n][i]=new;reverse[n][i]=old
        report.append({"key":k,"original_sha256":h,"patched_sha256":b.sha(new),"native_copies":cp,"spans":delta,"pages":pages,"options":opts})
    newtalks={n:b.rebuild_talk(talks[n],ch) for n,ch in changes.items()}
    out=b.rebuild_pack(pack,newtalks)
    restored=b.rebuild_pack(out,{n:b.rebuild_talk(newtalks[n],ch) for n,ch in reverse.items()})
    req(restored==pack,"Full archive reverse")
    req(sum(map(len,changes.values()))==145 and len(changes)==17 and b.sha(out)=="9f12553ac321212651f272a6f38ec99673d3786da888fa0c86e53c458762d810","Expected experiment hash")
    a.report.write_text(json.dumps({"entries":report,"audit":audit,"output_sha256":b.sha(out),"reverse_exact":True,"runtime_certified":False},ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    if a.output:
        with a.output.open("xb") as f:f.write(out)
if __name__=="__main__":main()
