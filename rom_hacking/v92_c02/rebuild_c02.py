#!/usr/bin/env python3
"""Rebuild C02 from pinned master. Decoded START outputs only; experimental."""
import argparse, collections, json, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p05"))
import batch_npc as b
pn,cm,st=b.pn,b.cm,b.st

def fnv(s):
    h=2166136261
    for c in s:h=((h^ord(c))*16777619)&0xffffffff
    return f"{h:08x}"

def records(t):
    return [pn.talk_record(t,i) for i in range(struct.unpack_from("<I",t)[0])]

def scan(old):
    m=b.PREFIX.match(old);b.req(m is not None,"Plain prefix")
    pos=m.end();start=pos;groups=[];lines=[]
    while True:
        g=[]
        while pos<len(old) and old[pos]==1:
            end=old.index(0,pos+1);g.append(old[pos+1:end].decode("cp932"));pos=end+1
        b.req(g and pos<len(old),"Native lines")
        groups.append(g);lines.extend(g)
        if old[pos:] in b.SUFFIX:return start,pos,groups,lines
        b.req(old[pos:pos+2]==b"\x02\x01","Intervening opcode")
        pos+=1

def text_of(r,allow):
    jp="\n".join(b.one_turn(r[6]))
    try:es=" ".join(b.one_turn(r[7]))
    except ValueError:
        b.req(allow and "\n\n" not in r[7].strip(),"Unknown speaker")
        es=r[7].strip().replace("\n"," ")
    return jp,es

def patch(old,p,r,codec,advance,allow):
    jp,es=text_of(r,allow);a,z,groups,lines=scan(old)
    b.req(jp=="\n".join(lines) and fnv(jp)==p["jp_fnv"] and fnv(es)==p["es_fnv"],"Master/source mismatch")
    b.req(not(set(jp+es)&b.CONTROLS),"Dynamic control")
    pages=b.paginate(es,advance)
    if p["status"]!="applied":
        b.req(len(pages)<len(groups),"Blocked page decision changed");return None
    b.req(len(pages)>=len(groups),"Original page count")
    b.req(" ".join(l for pg in pages for l in pg)==es,"Text loss")
    b.req(all(codec.decode(codec.encode(l))==l for pg in pages for l in pg),"Codec")
    dst=pn.es_pages(pages,codec);new=old[:a]+dst+old[z:]
    b.req(new[:a]+old[a:z]+new[a+len(dst):]==old,"Reverse delta")
    return new

def inner(raw,t):
    ix=st.index(raw);head=bytearray(raw[:16+32*len(ix)]);body=bytearray()
    for i,(n,(a,z)) in enumerate(ix.items()):
        body.extend(t if n=="talk00.dat" else raw[a:z])
        struct.pack_into("<I",head,16+32*i,len(body))
    out=bytes(head+body)
    b.req(st.assets(out)=={**st.assets(raw),"talk00.dat":t},"START integrity")
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("scriptpack","c01","start","dlc","output"):p.add_argument(n,type=Path)
    p.add_argument("--allow-experimental",action="store_true")
    a=p.parse_args();b.req(a.allow_experimental and not a.output.exists(),"New experimental output only")
    q=json.loads((HERE/"QA.json").read_text(encoding="utf8"));plan=json.loads((HERE/"PLAN.json").read_text(encoding="utf8"))
    master=cm.read_pinned(cm.MASTER,cm.MASTER_SHA);manifest=cm.read_pinned(cm.FONT,cm.FONT_SHA)
    codec=cm.Codec(manifest);s=a.start.read_bytes();advance=b.metrics(s,manifest,codec)
    lookup={(sec["id"],r[1],int(r[2]),int(r[0]),r[3]):r for sec in master["narrative"]["sections"] for r in sec["entries"]}
    def get(p):return lookup[p["section"],p["resource"],p["record"],p["event"],p["offset"]]
    pack=a.scriptpack.read_bytes();c01=a.c01.read_bytes()
    b.req(b.sha(pack)==q["scriptpack"]["source"] and b.sha(c01)==q["source_c01_sha256"],"Wrong pack source")
    old=pn.unpack_pack(pack);c=pn.unpack_pack(c01)
    b.req(old.keys()==c.keys(),"Directory mismatch")
    change=collections.defaultdict(dict);copies=collections.defaultdict(list);rr={}
    for n,t in old.items():
        if not(n.startswith("talk") and n.endswith("_jp.dat")):
            b.req(t==c[n],"Unexpected C01 change");continue
        x,y=records(t),records(c[n]);b.req(len(x)==len(y),"Count")
        for i,((h,o,d),(hh,oo,dd)) in enumerate(zip(x,y)):
            b.req(h[1:]==hh[1:],"C01 metadata")
            rr[n,i]=(h,o,d);copies[h[1],d].append((n,i))
            if d!=dd:change[n][i]=dd
    b.req(sum(map(len,change.values()))==1942,"C01 count")
    for x in plan["base"]:
        h,o,d=rr[x["resource"],x["record"]]
        b.req(h[1]==x["event"] and o==int(x["offset"],16),"Key")
        new=patch(d,x,get(x),codec,advance,False)
        if new is not None:
            for n,i in copies[h[1],d]:
                b.req(i not in change[n],"Overlap");change[n][i]=new
    result=b.rebuild_pack(pack,{n:b.rebuild_talk(old[n],r) for n,r in change.items()})
    b.req(sum(map(len,change.values()))==2722 and b.sha(result)==q["scriptpack"]["target"],"C02 pack hash")
    raw=st.decode(s);t=st.assets(raw)["talk00.dat"];rr=records(t);targets={};base_lookup={}
    for x in plan["start"]:
        h,o,d=rr[x["record"]];b.req(h[1]==x["event"] and o==int(x["offset"],16),"START key")
        new=patch(d,x,get(x),codec,advance,True)
        targets[x["record"]]=new;base_lookup[h[1],d]=new
    tnew=b.rebuild_talk(t,targets);rawnew=inner(raw,tnew)
    b.req(b.sha(tnew)==q["start"]["target_talk"] and b.sha(rawnew)==q["start"]["target_raw"],"START result")
    outputs={"SCRIPTPACK_C02.DAT":result,"START_BASE_C02.dec":rawnew}
    specific={}
    for v in q["variants"]:
        ed=(a.dlc/f'DL_JP_{v["first"]:02d}.EDAT').read_bytes()
        orig=st.get(ed);b.req(b.sha(orig)==v["source"],"DLC variant")
        r=st.decode(orig);t=st.assets(r)["talk00.dat"];rr=records(t)
        if v["first"]==0:
            for x in plan["dlc"]:
                h,o,d=rr[x["record"]];b.req(h[1]==x["event"] and o==int(x["offset"],16),"DLC key")
                specific[h[1],d]=patch(d,x,get(x),codec,advance,False)
        both={**base_lookup,**specific}
        changes={i:both[h[1],d] for i,(h,o,d) in enumerate(rr) if (h[1],d) in both}
        b.req(len(changes)==140,"DLC copy mapping")
        nr=inner(r,b.rebuild_talk(t,changes));b.req(b.sha(nr)==v["target_raw"],"DLC output hash")
        outputs[f'START_DLC_{v["first"]:02d}_C02.dec']=nr
    a.output.mkdir()
    for n,data in outputs.items():(a.output/n).write_bytes(data)
    print("C02 decoded resources verified; not an ISO or runtime-certified.")
if __name__=="__main__":main()
