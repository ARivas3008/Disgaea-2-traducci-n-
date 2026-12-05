#!/usr/bin/env python3
"""V92-P05 — full event 101 using the unmodified V92-P04 layout function."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p04"))
from apply_layout import layout, pn, cm, font_metric
sys.path.insert(0,str(HERE.parent/"start_jp"))
import start_jp_tool as st

def build(pack,raw,master,manifest,plan,qa):
    pn.require(pn.sha(pack)==qa["source_pack_sha256"],"Wrong original SCRIPTPACK")
    pn.require(pn.sha(raw)==qa["font_decoded_sha256"],"Wrong V91 font")
    pn.require(plan["master_blob"]==cm.MASTER_SHA and plan["font_manifest_blob"]==cm.FONT_SHA,"Source mismatch")
    codec=cm.Codec(manifest)
    ftd=st.assets(raw)["fontB.ftd"]
    fnt=st.assets(raw)["fontB.fnt"]
    def advance(c):
        n=14-(font_metric(ftd,codec,c)>>8)
        pn.require(0<n<=14,"Invalid metric")
        return n
    entry=next(r for s in master["narrative"]["sections"] if s["id"]==plan["section"] for r in s["entries"] if r[:4]==[str(plan["event"]),plan["resource"],str(plan["record"]),plan["offset"]])
    turns=lambda s:[t.split("\n")[1:] for t in s.strip().split("\n\n")]
    jp,es=turns(entry[6]),turns(entry[7])
    groups=plan["groups"]
    pn.require(len(jp)==len(es)==22 and len(groups)==35,"Inventory mismatch")
    for i in range(len(jp)):
        g=[x for x in groups if x["turn"]==i]
        pn.require([s for x in g for s in x["jp"]]==jp[i],"JP turn mismatch "+str(i))
        pn.require(" ".join(x["es"] for x in g)==" ".join(es[i]),"ES turn mismatch "+str(i))
    pn.require([g["turn"] for g in groups]==sorted(g["turn"] for g in groups),"Turn order")
    talk=pn.unpack_pack(pack)[plan["resource"]]
    pn.require(pn.sha(talk)==qa["source_talk_sha256"],"Wrong TALK")
    hdr,offset,old=pn.talk_record(talk,plan["record"])
    pn.require(hdr[1]==plan["event"] and offset==int(plan["offset"],16) and pn.sha(old)==qa["source_record_sha256"],"Wrong record")
    pieces=[];cursor=0;delta=0;reverse=[];missing=set();counts=[];max_width=0
    for g in groups:
        original=pn.jp_page(g["jp"]);start=g["offset"];end=start+len(original)
        pn.require(start>=cursor and end<len(old) and old[start:end]==original and old.count(original)==1 and old[end]==g["terminal"],"Original group mismatch")
        # The layout implementation is imported directly from P04, not reimplemented.
        pages=layout(g["es"],qa["width_candidate"],qa["rows_candidate"],advance)
        pn.require(" ".join(s for p in pages for s in p)==g["es"],"Word loss")
        pn.require(g["terminal"] in (2,3) or len(pages)==1,"Cannot insert waits before unverified control")
        for page in pages:
            for s in page:
                pn.require(codec.decode(codec.encode(s))==s,"Encoding loss")
                max_width=max(max_width,sum(map(advance,s)))
                for c in s:
                    if c!=" " and font_metric(fnt,codec,c)==0:missing.add(c)
        new=pn.es_pages(pages,codec)
        pieces.extend([old[cursor:start],new]);cursor=end
        reverse.append((start+delta,original,new));delta+=len(new)-len(original);counts.append(len(pages))
    pieces.append(old[cursor:]);record=b"".join(pieces)
    restored=bytearray(record)
    for pos,original,new in reversed(reverse):
        pn.require(restored[pos:pos+len(new)]==new,"Reverse offset")
        restored[pos:pos+len(new)]=original
    pn.require(bytes(restored)==old,"Nontext or original data changed")
    pn.require(counts==qa["original_group_page_counts"] and sum(counts)==42 and max_width==qa["max_line_width"],"Layout QA")
    pn.require(sorted(missing)==qa["missing_glyphs"],"Font coverage changed")
    pn.require(pn.sha(record)==qa["patched_record_sha256"],"Record SHA mismatch")
    newtalk,n=pn.rebuild_talk(talk,plan["record"],record)
    pn.require(n==970 and pn.sha(newtalk)==qa["patched_talk_sha256"],"TALK QA")
    out=pn.rebuild_pack(pack,plan["resource"],newtalk)
    pn.require(pn.sha(out)==qa["patched_pack_sha256"],"NISPACK QA")
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scriptpack",type=Path)
    p.add_argument("font_dec",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--allow-experimental",action="store_true",help="Static test only; colon glyph and renderer remain unverified")
    a=p.parse_args()
    pn.require(a.allow_experimental,"Experimental output: explicit opt-in required")
    pn.require(not a.output.exists() and a.output.resolve() not in {a.scriptpack.resolve(),a.font_dec.resolve()},"Output must be new")
    plan=cm.read_pinned(HERE/"EVENT101_PLAN.json","7f701d7b97b9bde0630e3bd44d7778bb98e424f1")
    qa=cm.read_pinned(HERE/"QA_EVENT101.json","0397de016b73cf6cea4ee1d0d71d83a83022e7c5")
    out=build(a.scriptpack.read_bytes(),a.font_dec.read_bytes(),cm.read_pinned(cm.MASTER,cm.MASTER_SHA),cm.read_pinned(cm.FONT,cm.FONT_SHA),plan,qa)
    a.output.write_bytes(out)
    print(json.dumps({"event":101,"groups":35,"pages":42,"missing_glyphs":[":"],"sha256":pn.sha(out),"runtime_certified":False},indent=2))
if __name__=="__main__":main()
