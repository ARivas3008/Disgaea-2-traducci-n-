#!/usr/bin/env python3
"""Recalculate event 101 with original P04 wrapping and RC03 FTD metrics.
Developer-only, emits layout audit, never an ISO or a release.
Width/rows must be supplied from independent runtime measurement.
"""
import argparse, hashlib, json, pathlib, struct, sys
import probe_doublebyte as probe
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p04"))
from apply_layout import pn, cm

def need(ok,msg):
    if not ok: raise ValueError(msg)

def load_plan():
    p=HERE.parent/"v92_p05_event101"/"EVENT101_PLAN.json"
    raw=p.read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    need(blob=="7f701d7b97b9bde0630e3bd44d7778bb98e424f1","Wrong approved event plan")
    plan=json.loads(raw)
    need(plan["master_blob"]==cm.MASTER_SHA,"Wrong editorial base")
    master=cm.read_pinned(cm.MASTER,cm.MASTER_SHA)
    entry=next(r for s in master["narrative"]["sections"] if s["id"]==plan["section"] for r in s["entries"] if r[:4]==[str(plan["event"]),plan["resource"],str(plan["record"]),plan["offset"]])
    turns=lambda t:[x.split("\n")[1:] for x in t.strip().split("\n\n")]
    jp,es=turns(entry[6]),turns(entry[7])
    need(len(jp)==len(es)==22 and len(plan["groups"])==35,"Turn inventory")
    for i in range(22):
        gs=[g for g in plan["groups"] if g["turn"]==i]
        need([line for g in gs for line in g["jp"]]==jp[i] and " ".join(g["es"] for g in gs)==" ".join(es[i]),"Master mismatch")
    return plan


def layout_bounded(text,width,rows,advance,max_chars=27):
    """P04 word packing with conservative RC03 double-byte row bound."""
    need(width>0 and 1<=rows<=3 and 1<=max_chars<=27,"Invalid bounded dimensions")
    need(text and "\0" not in text and "\n" not in text,"Invalid text")
    need(not any(c in text for c in "＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×"),"Control-bearing text")
    words=text.split(" ")
    need(all(words),"Whitespace needs manual review")
    measure=lambda s:sum(advance(c) for c in s)
    fits=lambda s:len(s)<=max_chars and measure(s)<=width
    lines=[];line=""
    for word in words:
        need(fits(word),"Indivisible word exceeds row capacity")
        candidate=line+" "+word if line else word
        if fits(candidate):line=candidate
        else:lines.append(line);line=word
    lines.append(line)
    need(" ".join(lines)==text and all(fits(s) for s in lines),"Text or capacity mismatch")
    return [lines[i:i+rows] for i in range(0,len(lines),rows)]

def run(src,width,rows):
    need(width>0 and 1<=rows<=3,"Conservative RC03 dimensions")
    plan=load_plan()
    font,codes=probe.font_aliases(src)
    ranges=probe.member_ranges(font)
    fnt=font[slice(*ranges["fontB.fnt"])]
    ftd=font[slice(*ranges["fontB.ftd"])]
    # Strict: do not mix ASCII or ordinary CP932 fallback with F0 proportional prose.
    chars=sorted(set("".join(g["es"] for g in plan["groups"])))
    advances={}; missing={}
    for c in chars:
        b=codes.get(c)
        if b is None or len(b)!=2 or b[0]!=0xf0:
            missing[c]="No verified private alias";continue
        k=probe.index(b)
        if 2*k+2>min(len(fnt),len(ftd)):
            missing[c]="Table range";continue
        glyph=struct.unpack_from("<H",fnt,2*k)[0]
        high=struct.unpack_from("<H",ftd,2*k)[0]>>8
        if not glyph or high>=15:
            missing[c]="Missing glyph or fallback metric";continue
        advances[c]=15-high
    jp_bytes=sum(len(pn.jp_page(g["jp"])) for g in plan["groups"])
    minimum=2774-jp_bytes+sum(2*len(g["es"])+2 for g in plan["groups"])
    report={"groups":35,"editorial_turns":22,"metric_formula":"15 - (FTD[index] >> 8)","width_input":width,"rows_input":rows,"max_doublebyte_chars_per_line":27,"max_payload_bytes_per_line":54,"row_limit_status":"conservative until native buffer allocation and third row are certified","minimum_record_bytes":minimum,"minimum_growth":minimum-2774,"historical_alias_savings":619,"minimum_remaining_growth":minimum-2774-619,"advances":advances,"missing":missing,"runtime_certified":False,"pages":None,"fits_historical_slot":False}
    if missing:
        return report
    results=[]
    for g in plan["groups"]:
        pages=layout_bounded(g["es"],width,rows,advances.__getitem__)
        need(" ".join(line for page in pages for line in page)==g["es"],"Word loss")
        if g["terminal"] not in (2,3) and len(pages)>1:
            report["blocked_control"]={"offset":g["offset"],"terminal":g["terminal"]}
            return report
        encoded=b"\x02".join(b"".join(b"\x01"+b"".join(codes[c] for c in line)+b"\x00" for line in page) for page in pages)
        results.append({"offset":g["offset"],"pages":pages,"bytes":len(encoded),"widths":[[sum(advances[c] for c in line) for line in page] for page in pages]})
    report["pages"]=sum(len(g["pages"]) for g in results)
    report["record_bytes"]=2774-jp_bytes+sum(g["bytes"] for g in results)
    report["fits_historical_slot"]=report["record_bytes"]-2774<=619
    report["layout"]=results
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rc02_start_decoded",type=pathlib.Path)
    p.add_argument("--width",type=int,required=True);p.add_argument("--rows",type=int,required=True)
    a=p.parse_args();need(a.width>0 and a.rows>0,"Invalid dimensions")
    print(json.dumps(run(a.rc02_start_decoded.read_bytes(),a.width,a.rows),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
