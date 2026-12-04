#!/usr/bin/env python3
"""Reproduce P07-A experimental scenes 102/103, keeping the special 0B message.
Input: original SCRIPTPACK and original START, exact revisions only."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p06"))
import reinsert_simple as p
b,pn,cm=p.b,p.pn,p.cm

def flattened(text):
    # Known scenes have exactly one editorial speaker label per paragraph.
    # Preserve JP indentation; labels are not native strings.
    return [v for turn in text.strip().split("\n\n") for v in turn.split("\n")[1:]]

def apply_scene(old,entry,s,codec,advance):
    b.req(b.sha(old)==s["original_sha256"] and len(old)==s["original_bytes"],"Wrong scene")
    jp=flattened(entry[6]);es=" ".join(flattened(entry[7]))
    b.req(p.fnv("\n".join(jp))==s["jp_fnv"] and p.fnv(es)==s["es_fnv"],"Master sequence mismatch")
    words=es.split(" ");j=k=cursor=0;parts=[];deltas=[];report=[]
    for i,(nj,ne,pos,terminal) in enumerate(s["groups"]):
        src=pn.jp_page(jp[j:j+nj]);j+=nj
        text=" ".join(words[k:k+ne]);k+=ne
        end=pos+len(src)
        b.req(pos>=cursor and old[pos:end]==src and end<len(old) and old[end]==terminal,"Original group mismatch")
        if i in s["skip"]:continue
        b.req(terminal in (2,3) and text,"Unsupported group")
        pages=b.paginate(text,advance)
        b.req(" ".join(line for pg in pages for line in pg)==text,"Text loss")
        b.req(all(codec.decode(codec.encode(l))==l for pg in pages for l in pg),"Codec")
        new=pn.es_pages(pages,codec)
        parts.extend([old[cursor:pos],new]);cursor=end
        deltas.append((sum(map(len,parts))-len(new),new,src))
        report.append({"group":i,"pages":pages,"widths":[[sum(map(advance,l)) for l in pg] for pg in pages]})
    b.req(j==len(jp) and k==len(words),"Unconsumed master text")
    parts.append(old[cursor:]);result=b"".join(parts);restored=result
    for pos,new,src in reversed(deltas):
        b.req(restored[pos:pos+len(new)]==new,"Reverse span")
        restored=restored[:pos]+src+restored[pos+len(new):]
    b.req(restored==old,"Nontext/reverse mismatch")
    b.req(len(report)==s["patched_groups"] and sum(len(r["pages"]) for r in report)==s["pages"],"Page counts")
    b.req(len(result)==s["patched_bytes"] and b.sha(result)==s["patched_sha256"],"Output record hash")
    return result,report

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scriptpack",type=Path);ap.add_argument("original_start",type=Path);ap.add_argument("report",type=Path)
    ap.add_argument("--output",type=Path);ap.add_argument("--allow-experimental",action="store_true")
    a=ap.parse_args()
    paths=[a.scriptpack.resolve(),a.original_start.resolve(),a.report.resolve()]+([a.output.resolve()] if a.output else [])
    b.req(len(paths)==len(set(paths)) and not a.report.exists() and (not a.output or not a.output.exists()),"Use new output paths")
    b.req(not a.output or a.allow_experimental,"Experimental permission required")
    q=json.loads((HERE/"QA.json").read_text(encoding="utf8"))
    m=cm.read_pinned(cm.MASTER,cm.MASTER_SHA);manifest=cm.read_pinned(cm.FONT,cm.FONT_SHA);codec=cm.Codec(manifest)
    b.req(q["master_blob"]==cm.MASTER_SHA and q["font_blob"]==cm.FONT_SHA,"Pinned sources")
    advance=b.metrics(a.original_start.read_bytes(),manifest,codec)
    pack=a.scriptpack.read_bytes();b.req(b.sha(pack)==q["original_pack_sha256"],"Wrong pack")
    talk=pn.unpack_pack(pack)["talk01_jp.dat"]
    b.req(b.sha(talk)==q["original_talk_sha256"],"Wrong TALK")
    changes={};report=[]
    for s in q["events"]:
        entry=next(r for sec in m["narrative"]["sections"] if sec["id"]==s["section"] for r in sec["entries"] if r[:4]==[str(s["event"]),"talk01_jp.dat",str(s["record"]),s["offset"]])
        h,o,old=pn.talk_record(talk,s["record"]);b.req(h[1]==s["event"] and o==int(s["offset"],16),"Native key")
        changes[s["record"]],rows=apply_scene(old,entry,s,codec,advance)
        report.append({"event":s["event"],"groups":rows,"skipped":s["skip"]})
    nt=b.rebuild_talk(talk,changes);out=b.rebuild_pack(pack,{"talk01_jp.dat":nt})
    b.req(b.sha(nt)==q["patched_talk_sha256"] and b.sha(out)==q["patched_pack_sha256"] and len(out)==q["patched_bytes"],"Output archive hash")
    a.report.write_text(json.dumps({"events":report,"sha256":b.sha(out),"runtime_certified":False},ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    if a.output:a.output.write_bytes(out)
    print("P07-A: 59 native groups / 75 pages; event 103 complete, event 102 special message pending.")
if __name__=="__main__":main()
