#!/usr/bin/env python3
"""V92-P05: conservative batch reinsertion of plain NPC dialogue, base SCRIPTPACK.
No runtime certification. Complex events and choices are explicitly blocked."""
import argparse, collections, hashlib, json, re, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p03"))
sys.path.insert(0,str(HERE.parent/"start_jp"))
import paginate_native as pn
import compile_master as cm
import start_jp_tool as st

PACK_SHA="9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812"
START_SHA="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"
PROBE={2002121,2002151,2002141,2002241,2002221,2002301,2002181,2002281,2002161,2002102,2002122}
PREFIX=re.compile(rb"\x07\x02\x00\x05.."+bytes.fromhex("04ffff0000000effff00000018ffff00000008ffff00"),re.S)
SUFFIX={bytes.fromhex("03ff"),bytes.fromhex("03ff0b000000")}
CONTROLS=set("＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×")
WIDTH=272
ROWS=3
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)

def one_turn(text):
    paragraphs=text.strip().split("\n\n")
    req(len(paragraphs)==1,"multiple turns or blank-line structure")
    first,*rest=paragraphs[0].splitlines()
    m=re.fullmatch(r"([^:：]+)[:：]\s*(.*)",first)
    req(m is not None,"unresolved speaker boundary")
    lines=([m[2]] if m[2] else [])+rest
    req(lines and all(lines),"empty dialogue line")
    return lines

def metrics(start,manifest,codec):
    req(sha(start)==START_SHA,"Wrong original START")
    ftd=st.assets(st.decode(start))["fontB.ftd"]
    req(sha(ftd)=="f1b15ed72bb5baff8f3f492e97e54b24b77f12e0e019739b5d9a61ad195d1b00","Wrong FTD")
    overrides={r["character"]:int(r["metric"],16) for r in manifest["rows"]}
    def advance(c):
        if c in overrides:metric=overrides[c]
        else:
            b=codec.encode(c)
            if len(b)==1:i=b[0]-31
            else:
                lead,trail=b
                i=96+((lead-0x81) if lead<0xe0 else (lead-0xe0+31))*192+trail-0x40
            req(0<=2*i<=len(ftd)-2,"Invalid metric index")
            metric=struct.unpack_from("<H",ftd,2*i)[0]
        v=14-(metric>>8)
        req(0<v<=14,"Unresolved advance")
        return v
    return advance

def paginate(text,advance):
    req(not (set(text)&CONTROLS),"dynamic control/variable")
    words=text.split(" ")
    req(all(words) and all(not any(ord(c)<32 for c in w) for w in words),"special whitespace")
    width=lambda s:sum(map(advance,s))
    lines=[];line=""
    for w in words:
        req(width(w)<=WIDTH,"indivisible word wider than box")
        candidate=line+" "+w if line else w
        if width(candidate)<=WIDTH:line=candidate
        else:lines.append(line);line=w
    lines.append(line)
    req(" ".join(lines)==text and all(width(s)<=WIDTH for s in lines),"layout loss")
    return [lines[i:i+ROWS] for i in range(0,len(lines),ROWS)]

def rebuild_talk(b,changes):
    n=struct.unpack_from("<I",b)[0];base=8+32*n
    header=bytearray(b[:base])
    first=struct.unpack_from("<I",b,8)[0]
    body=bytearray(b[base:base+first])
    for i in range(n):
        a,_,old=pn.talk_record(b,i)
        struct.pack_into("<I",header,8+32*i,len(body))
        body.extend(changes.get(i,old))
    result=bytes(header+body)
    for i in range(n):
        a,_,old=pn.talk_record(b,i);aa,_,new=pn.talk_record(result,i)
        req(a[1:]==aa[1:] and new==changes.get(i,old),"TALK record verification")
    return result

def rebuild_pack(b,changes):
    rows=pn.pack_rows(b);out=bytearray(b[:rows[0][2]])
    for i,(t,n,o,z,aux) in enumerate(rows):
        if i:out.extend(b"\0"*(-len(out)%2048))
        d=changes.get(n,b[o:o+z])
        struct.pack_into("<II",out,t+32,len(out),len(d));out.extend(d)
    result=bytes(out)
    req(pn.unpack_pack(result)=={**pn.unpack_pack(b),**changes},"NISPACK member verification")
    for t,n,o,z,aux in rows:
        req(result[t:t+32]==b[t:t+32] and struct.unpack_from("<I",result,t+40)[0]==aux,"Directory metadata")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scriptpack",type=Path);p.add_argument("original_start",type=Path);p.add_argument("report",type=Path)
    p.add_argument("--output",type=Path,help="Experimental output only; requires --allow-partial")
    p.add_argument("--allow-partial",action="store_true")
    p.add_argument("--probe",action="store_true",help="Reproduce eleven verified NPC texts only")
    a=p.parse_args()
    paths=[a.scriptpack.resolve(),a.original_start.resolve(),a.report.resolve()]+([a.output.resolve()] if a.output else [])
    req(len(paths)==len(set(paths)) and not a.report.exists() and (not a.output or not a.output.exists()),"Use new output paths")
    req(not a.output or a.allow_partial,"Explicit permission required for partial output")
    pack=a.scriptpack.read_bytes();req(sha(pack)==PACK_SHA,"Wrong SCRIPTPACK")
    master=cm.read_pinned(cm.MASTER,cm.MASTER_SHA);manifest=cm.read_pinned(cm.FONT,cm.FONT_SHA)
    codec=cm.Codec(manifest);advance=metrics(a.original_start.read_bytes(),manifest,codec)
    talks={n:b for n,b in pn.unpack_pack(pack).items() if re.fullmatch(r"talk\d+_jp\.dat",n)}
    records={};copies=collections.defaultdict(list)
    for n,b in talks.items():
        for i in range(struct.unpack_from("<I",b)[0]):
            h,o,d=pn.talk_record(b,i);records[n,i]=(h[1],o,d)
            copies[h[1],d].append((n,i))
    results=[];plans=collections.defaultdict(list)
    inventory=[(s["id"],r) for s in master["narrative"]["sections"] for r in s["entries"]]
    req(len(inventory)==1704,"Master inventory mismatch")
    for section,r in inventory:
        ev,n,idx,off=r[:4];item={"section":section,"event":ev,"resource":n,"record":idx,"offset":off}
        results.append(item)
        if a.probe and not (n=="talk01_jp.dat" and str(ev).isdigit() and int(ev) in PROBE):
            item["status"]="not_selected";continue
        try:
            key=(n,int(idx));event,offset,old=records[key]
            req(event==int(ev) and offset==int(off,16),"native key mismatch")
            jp=one_turn(r[6]);es=" ".join(one_turn(r[7]))
            req(not (set("".join(jp))&CONTROLS),"JP controls")
            src=pn.jp_page(jp)
            req(old.count(src)==1,"ambiguous source group")
            i=old.index(src);end=i+len(src)
            req(PREFIX.fullmatch(old[:i]) and old[end:] in SUFFIX,"not a single plain NPC group")
            pages=paginate(es,advance)
            req(all(codec.decode(codec.encode(line))==line for page in pages for line in page),"codec roundtrip")
            dst=pn.es_pages(pages,codec);new=old[:i]+dst+old[end:]
            req(new[:i]+src+new[i+len(dst):]==old,"reversal mismatch")
            item.update(status="candidate",pages=pages,widths=[[sum(map(advance,l)) for l in pg] for pg in pages],native_copies=len(copies[event,old]))
            plans[event,old].append((new,item))
        except (ValueError,KeyError,IndexError,TypeError,UnicodeError,struct.error) as exc:
            item.update(status="blocked",reason=str(exc) or type(exc).__name__)
    changes=collections.defaultdict(dict)
    for key,pp in plans.items():
        if len({new for new,_ in pp})!=1:
            for _,item in pp:item.update(status="blocked",reason="conflicting translations for exact native copies")
            continue
        new=pp[0][0]
        for n,i in copies[key]:
            req(i not in changes[n],"overlapping native plan")
            changes[n][i]=new
        for _,item in pp:item["status"]="static_candidate"
    newtalks={n:rebuild_talk(talks[n],p) for n,p in changes.items()}
    out=rebuild_pack(pack,newtalks)
    counts=dict(collections.Counter(x["status"] for x in results))
    native_count=sum(map(len,changes.values()))
    report={"version":"V92-P05","master_blob":cm.MASTER_SHA,"font_blob":cm.FONT_SHA,"source_pack_sha256":sha(pack),
      "scope":"base SCRIPTPACK plain single-group NPC only", "width_candidate":WIDTH,"rows_candidate":ROWS,
      "counts":counts,"native_records_modified":native_count,"talk_files_modified":len(newtalks),
      "other_records_unchanged_in_modified_talks":sum(struct.unpack_from("<I",talks[n])[0] for n in newtalks)-native_count,
      "other_pack_members_unchanged":len(pn.unpack_pack(pack))-len(newtalks),
      "output_pack_sha256":sha(out),"output_bytes":len(out),"runtime_certified":False,"release_ready":False,"entries":results}
    if a.probe:
        req(counts.get("static_candidate")==11 and native_count==143 and sha(out)=="bbfb072eeb7be8f04e0fa5c37f508e7ef802910d2165ee0ab75d2c0db2a5e249","Probe output differs")
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    if a.output:a.output.write_bytes(out)
    print(json.dumps({k:v for k,v in report.items() if k!="entries"},indent=2))
if __name__=="__main__":main()
