#!/usr/bin/env python3
"""Metric-based candidate: use the actual FontB metrics, not a fixed character count.
The formula and scene width are provisional until PPSSPP confirms rendering."""
import argparse, json, struct
from pathlib import Path
import paginate_native as pn
import compile_master as cm
def font_metric(font,codec,c):
    b=codec.encode(c)
    if len(b)==1: idx=b[0]-31
    else:
        lead,trail=b
        idx=96+((lead-0x81) if lead<0xe0 else (lead-0xe0+31))*192+trail-0x40
    return struct.unpack_from("<H",font,2*idx)[0]
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("scriptpack",type=Path)
    a.add_argument("font_dec",type=Path)
    a.add_argument("output",type=Path)
    args=a.parse_args()
    pn.require(args.output.resolve() not in {args.scriptpack.resolve(),args.font_dec.resolve()},"Refusing source overwrite")
    plan=cm.read_pinned(pn.HERE/"PIXEL_PLAN.json","e9e96f5a61bc89c3aef30435e6dd5ee1a59adec7")
    qa=cm.read_pinned(pn.HERE/"QA_PIXEL.json","65fa87421eb26efa48ff2a59091b1690e88efce3")
    master=cm.read_pinned(cm.MASTER,cm.MASTER_SHA)
    manifest=cm.read_pinned(cm.FONT,cm.FONT_SHA)
    codec=cm.Codec(manifest)
    raw=args.font_dec.read_bytes()
    pn.require(pn.sha(raw)==qa["font_decoded_sha256"],"Wrong patched START")
    n=struct.unpack_from("<I",raw)[0];base=16+32*n;pos=base;assets={}
    for i in range(n):
        off=16+32*i;end=base+struct.unpack_from("<I",raw,off)[0]
        name=raw[off+4:off+32].split(b"\0",1)[0].decode("ascii")
        pn.require(pos<=end<=len(raw),"Invalid START directory")
        assets[name]=raw[pos:end];pos=end
    pn.require(pos==len(raw),"Unexpected START trailing bytes")
    metrics=plan["layout"]["metrics"]
    # Use standard CP932 for JP symbols and the V91 mapping for ES.
    for c,value in metrics.items():
        pn.require(font_metric(assets["fontB.ftd"],codec,c)==value,"Metric mismatch "+repr(c))
    def advance(c):return 14-(metrics[c]>>8)
    def width(s):return sum(advance(c) for c in s)
    limit=max(width(x) for g in plan["groups"] for x in g["jp"])
    pn.require(limit==plan["layout"]["width_candidate"]==272,"Width candidate mismatch")
    def pager(s):
        out=[]
        while width(s)>limit:
            i=w=0
            while i<len(s) and w+advance(s[i])<=limit:
                w+=advance(s[i]);i+=1
            k=s.rfind(" ",0,i)
            pn.require(k>=0,"Indivisible text exceeds width")
            out.append(s[:k+1]);s=s[k+1:]
        out.append(s)
        return [out[i:i+3] for i in range(0,len(out),3)]
    for g in plan["groups"]:
        pages=pager(g["es"])
        pn.require(pages==g["pages"] and [[width(x) for x in l] for l in pages]==g["widths"],"Layout mismatch")
    result=pn.build(args.scriptpack.read_bytes(),master,manifest,plan,qa,pager)
    args.output.write_bytes(result)
    print(json.dumps({"bytes":len(result),"sha256":pn.sha(result),"pages":9,"runtime_certified":False},indent=2))
if __name__=="__main__":main()
