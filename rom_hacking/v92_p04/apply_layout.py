#!/usr/bin/env python3
"""V92-P04: full use of the candidate dialogue area before adding a page.
Uses the V92-P03 TALK/NISPACK reconstructors; never modifies the source ISO.
Layout is provisional, pending measured renderer dimensions and input tests."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p03"))
import paginate_native as pn
from paginate_pixels import font_metric
import compile_master as cm

def layout(text,width,rows,advance):
    pn.require(width>0 and rows>0 and text and "\0" not in text and "\n" not in text,"Invalid layout input")
    # Only plain prose; do not infer the expansion or semantics of runtime variables.
    pn.require(not any(c in text for c in "＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×"),"Control-bearing text requires explicit layout")
    words=text.split(" ")
    pn.require(all(words),"Whitespace needs manual review")
    measure=lambda s:sum(advance(c) for c in s)
    lines=[];line=""
    for word in words:
        pn.require(measure(word)<=width,"Indivisible word too wide")
        candidate=line+" "+word if line else word
        if measure(candidate)<=width:line=candidate
        else:lines.append(line);line=word
    lines.append(line)
    pn.require(" ".join(lines)==text and all(measure(s)<=width for s in lines),"Text or width mismatch")
    return [lines[i:i+rows] for i in range(0,len(lines),rows)]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scriptpack",type=Path)
    p.add_argument("font_dec",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    pn.require(not a.output.exists() and a.output.resolve() not in {a.scriptpack.resolve(),a.font_dec.resolve()},"Output must be new")
    q=json.loads((HERE/"QA.json").read_text(encoding="utf8"))
    m=cm.read_pinned(cm.MASTER,cm.MASTER_SHA)
    codec=cm.Codec(cm.read_pinned(cm.FONT,cm.FONT_SHA))
    raw=a.font_dec.read_bytes()
    pn.require(pn.sha(raw)=="118986675c6d5a3e5d75e408a88beea449915d5b5fafb647352596cf64db722b","Wrong V91 font")
    sys.path.insert(0,str(HERE.parent/"start_jp"))
    import start_jp_tool as st
    ftd=st.assets(raw)["fontB.ftd"]
    def advance(c):
        n=14-(font_metric(ftd,codec,c)>>8)
        pn.require(0<n<=14,"Invalid glyph advance")
        return n
    pack=a.scriptpack.read_bytes()
    pn.require(pn.sha(pack)==q["source_pack_sha256"],"Wrong original pack")
    talk=pn.unpack_pack(pack)[q["resource"]]
    pn.require(pn.sha(talk)==q["source_talk_sha256"],"Wrong TALK")
    hdr,offset,old=pn.talk_record(talk,q["record"])
    pn.require(hdr[1]==101 and offset==0x29ceb and pn.sha(old)==q["source_record_sha256"],"Wrong record")
    entry=next(r for s in m["narrative"]["sections"] if s["id"]=="CMP02" for r in s["entries"] if r[:4]==["101","talk01_jp.dat","920","0x29CEB"])
    es=[t.split("\n")[1:] for t in entry[7].strip().split("\n\n")]
    jp=[t.split("\n")[1:] for t in entry[6].strip().split("\n\n")]
    for i,j,k in [(0,2,2),(2,3,3),(3,5,7)]:
        pn.require(" ".join(g["es"] for g in q["groups"][i:j])==" ".join(es[k]),"Master ES mismatch")
        pn.require([v for g in q["groups"][i:j] for v in g["jp"]]==jp[k],"Master JP mismatch")
    pieces=[];cursor=0;patches=[]
    for g in q["groups"]:
        orig=pn.jp_page(g["jp"]);start=g["offset"];end=start+len(orig)
        pn.require(start>=cursor and old.count(orig)==1 and old[start:end]==orig and old[end]==g["terminal"],"Wrong original group")
        pages=layout(g["es"],272,3,advance)
        pn.require(pages==g["pages"] and [[sum(map(advance,s)) for s in page] for page in pages]==g["widths"],"Layout mismatch")
        pn.require(all(codec.decode(codec.encode(s))==s for page in pages for s in page),"Encoding mismatch")
        new=pn.es_pages(pages,codec)
        pieces.extend([old[cursor:start],new]);cursor=end;patches.append((orig,new))
    pieces.append(old[cursor:]);record=b"".join(pieces)
    restored=record
    for orig,new in reversed(patches):
        pn.require(restored.count(new)==1,"Ambiguous reverse delta")
        restored=restored.replace(new,orig,1)
    pn.require(restored==old and pn.sha(record)==q["patched_record_sha256"],"Record verification")
    newtalk,n=pn.rebuild_talk(talk,q["record"],record)
    pn.require(n==970 and pn.sha(newtalk)==q["patched_talk_sha256"],"TALK verification")
    out=pn.rebuild_pack(pack,q["resource"],newtalk)
    pn.require(pn.sha(out)==q["patched_pack_sha256"],"NISPACK verification")
    a.output.write_bytes(out)
    print("Five original dialogue groups, five pages, no extra waits. Static test only.")
if __name__=="__main__":main()
