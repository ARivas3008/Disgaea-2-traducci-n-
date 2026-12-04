#!/usr/bin/env python3
"""Reproduce P06 against the pinned master and original SCRIPTPACK/START.
Uses P05 native reconstructors. Only the explicitly verified 117 entries.
No game binaries distributed; output is experimental, not ISO-ready."""
import argparse,collections,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p05"))
import batch_npc as b
pn,cm,st=b.pn,b.cm,b.st
def fnv(s):
    h=2166136261
    for c in s:h=((h^ord(c))*16777619)&0xffffffff
    return f"{h:08x}"
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scriptpack",type=Path);ap.add_argument("original_start",type=Path)
    ap.add_argument("report",type=Path);ap.add_argument("--output",type=Path)
    ap.add_argument("--allow-experimental",action="store_true")
    a=ap.parse_args()
    paths=[a.scriptpack.resolve(),a.original_start.resolve(),a.report.resolve()]+([a.output.resolve()] if a.output else [])
    b.req(len(paths)==len(set(paths)) and not a.report.exists() and (not a.output or not a.output.exists()),"Use new paths")
    b.req(not a.output or a.allow_experimental,"Explicit experimental permission required")
    plan=json.loads((HERE/"PLAN.json").read_text(encoding="utf8"))
    qa=json.loads((HERE/"QA.json").read_text(encoding="utf8"))
    master=cm.read_pinned(cm.MASTER,cm.MASTER_SHA);manifest=cm.read_pinned(cm.FONT,cm.FONT_SHA)
    b.req(plan["master_blob"]==cm.MASTER_SHA==qa["master_blob"],"Master mismatch")
    codec=cm.Codec(manifest);start=a.original_start.read_bytes();advance=b.metrics(start,manifest,codec)
    pack=a.scriptpack.read_bytes();b.req(b.sha(pack)==b.PACK_SHA,"Wrong original pack")
    talks={n:d for n,d in pn.unpack_pack(pack).items() if n.startswith("talk") and n.endswith("_jp.dat")}
    records={};copies=collections.defaultdict(list)
    for n,d in talks.items():
        for i in range(struct.unpack_from("<I",d)[0]):
            h,o,body=pn.talk_record(d,i);records[n,i]=(h[1],o,body);copies[h[1],body].append((n,i))
    lookup={(s["id"],r[1],int(r[2]),int(r[0]),r[3]):r for s in master["narrative"]["sections"] for r in s["entries"]}
    changes=collections.defaultdict(dict);report=[];sequence=[]
    for p in plan["entries"]:
        n,i,ev=p["resource"],p["record"],p["event"]
        r=lookup[p["section"],n,i,ev,p["offset"]]
        jp="\n".join(b.one_turn(r[6]));es=" ".join(b.one_turn(r[7]))
        b.req(fnv(jp)==p["jp_fnv1a"] and fnv(es)==p["es_fnv1a"],"Text fingerprint")
        sequence.append(f"{int(n[4:6])}:{i}:{ev}:{fnv(jp)}:{es}")
        event,offset,old=records[n,i]
        b.req(event==ev and offset==int(p["offset"],16),"Native key")
        b.req(not (set(jp+es)&b.CONTROLS),"Dynamic control")
        src=pn.jp_page(jp.split("\n"));b.req(old.count(src)==1,"Ambiguous original group")
        pos=old.index(src);end=pos+len(src)
        b.req(b.PREFIX.fullmatch(old[:pos]) and old[end:] in b.SUFFIX,"Native shape mismatch")
        pages=b.paginate(es,advance)
        b.req(" ".join(l for pg in pages for l in pg)==es,"Text loss")
        b.req(all(codec.decode(codec.encode(l))==l for pg in pages for l in pg),"Codec roundtrip")
        dst=pn.es_pages(pages,codec);new=old[:pos]+dst+old[end:]
        b.req(new[:pos]+src+new[pos+len(dst):]==old,"Reverse delta")
        for nm,j in copies[ev,old]:
            b.req(j not in changes[nm],"Overlapping native records")
            changes[nm][j]=new
        report.append({**p,"pages":pages,"widths":[[sum(map(advance,l)) for l in pg] for pg in pages],"native_copies":len(copies[ev,old]),"missing_glyph_colon":":" in es})
    b.req(len(report)==117 and fnv("\n".join(sequence))==plan["source_sequence_fnv1a"]==qa["source_sequence_fnv1a"],"Master sequence mismatch")
    newtalks={n:b.rebuild_talk(talks[n],r) for n,r in changes.items()}
    out=b.rebuild_pack(pack,newtalks)
    b.req(sum(map(len,changes.values()))==1514 and len(newtalks)==17,"Native count mismatch")
    b.req(len(out)==qa["output_bytes"] and b.sha(out)==qa["output_pack_sha256"],"Output hash mismatch")
    result={"version":"V92-P06","native_records":1514,"editorial_entries":117,"output_sha256":b.sha(out),"runtime_certified":False,"release_ready":False,"entries":report}
    a.report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    if a.output:a.output.write_bytes(out)
    print("117 unique texts / 1514 native records; exact experimental hash verified.")
if __name__=="__main__":main()
