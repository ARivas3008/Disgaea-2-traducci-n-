#!/usr/bin/env python3
"""Reproduce P06-B environment-message experiment; no release output."""
import argparse,collections,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p06"))
import reinsert_simple as p
b,pn,cm=p.b,p.pn,p.cm
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scriptpack",type=Path);ap.add_argument("original_start",type=Path)
    ap.add_argument("report",type=Path);ap.add_argument("--output",type=Path)
    ap.add_argument("--allow-experimental",action="store_true");a=ap.parse_args()
    paths=[a.scriptpack.resolve(),a.original_start.resolve(),a.report.resolve()]+([a.output.resolve()] if a.output else [])
    b.req(len(paths)==len(set(paths)) and not a.report.exists() and (not a.output or not a.output.exists()),"Use new paths")
    b.req(not a.output or a.allow_experimental,"Experimental permission required")
    q=json.loads((HERE/"QA.json").read_text(encoding="utf8"))
    m=cm.read_pinned(cm.MASTER,cm.MASTER_SHA);manifest=cm.read_pinned(cm.FONT,cm.FONT_SHA);codec=cm.Codec(manifest)
    advance=b.metrics(a.original_start.read_bytes(),manifest,codec)
    pack=a.scriptpack.read_bytes();b.req(b.sha(pack)==q["source_pack_sha256"],"Wrong pack")
    cv=json.loads((HERE/"COVERAGE.json").read_text(encoding="utf8"))
    keys={(e["section"],e["resource"],str(e["record"]),str(e["event"]),e["offset"]) for e in cv["entries"] if e["status"]=="p06_environment_static_independent"}
    talks={n:d for n,d in pn.unpack_pack(pack).items() if n.startswith("talk") and n.endswith("_jp.dat")}
    records={};copies=collections.defaultdict(list)
    for n,d in talks.items():
        for i in range(struct.unpack_from("<I",d)[0]):
            h,o,x=pn.talk_record(d,i);records[n,i]=(h[1],o,x);copies[h[1],x].append((n,i))
    changes=collections.defaultdict(dict);sequence=[];report=[]
    for s in m["narrative"]["sections"]:
        for r in s["entries"]:
            ev,n,idx,off=r[:4]
            if (s["id"],n,idx,ev,off) not in keys:continue
            i=int(idx);ev=int(ev);jp=b.one_turn(r[6]);es=r[7].strip()
            if i==277 and n=="talk01_jp.dat":
                suffix=q["editorial_annotation_excluded"];b.req(es.endswith(suffix),"Missing known editorial annotation");es=es[:-len(suffix)]
            es=es.replace("\n"," ")
            b.req(not(set("".join(jp)+es)&b.CONTROLS),"Unexpected marker")
            sequence.append("\t".join([n[4:6],idx,str(ev),off,p.fnv("\n".join(jp)),es]))
            event,o,old=records[n,i];b.req(event==ev and o==int(off,16),"Wrong native key")
            src=pn.jp_page(jp);b.req(old.count(src)==1,"Ambiguous source");pos=old.index(src);end=pos+len(src)
            b.req(b.PREFIX.fullmatch(old[:pos]) and old[end:] in b.SUFFIX,"Native shape")
            pages=b.paginate(es,advance);b.req(len(pages)==1 and " ".join(pages[0])==es,"Layout")
            b.req(all(codec.decode(codec.encode(l))==l for l in pages[0]),"Codec")
            dst=pn.es_pages(pages,codec);new=old[:pos]+dst+old[end:]
            b.req(new[:pos]+src+new[pos+len(dst):]==old,"Reversal")
            for nm,j in copies[ev,old]:
                b.req(j not in changes[nm],"Overlap");changes[nm][j]=new
            report.append({"resource":n,"record":i,"event":ev,"pages":pages,"copies":len(copies[ev,old])})
    b.req(len(report)==38 and p.fnv("\n".join(sequence))==q["source_sequence_fnv1a"],"Master sequence")
    newtalk={n:b.rebuild_talk(talks[n],c) for n,c in changes.items()}
    out=b.rebuild_pack(pack,newtalk)
    b.req(sum(map(len,changes.values()))==425 and len(newtalk)==17 and b.sha(out)==q["output_pack_sha256"],"Output QA")
    a.report.write_text(json.dumps({"entries":report,"sha256":b.sha(out),"runtime_certified":False},ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    if a.output:a.output.write_bytes(out)
    print("38 environment messages / 425 native records; static experiment.")
if __name__=="__main__":main()
