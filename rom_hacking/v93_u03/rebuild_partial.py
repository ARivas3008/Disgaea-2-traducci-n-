#!/usr/bin/env python3
"""V93-U03: reconstruct only N01 narrative, exact S02 FontB and V92 event 101.
Experimental diagnostic candidate; do not replace N01 or U01 with this output.
"""
import argparse, collections, hashlib, json, pathlib, re, subprocess, sys, tempfile
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v93_n01"))
import apply_narrative as n
m=n.m

def require(ok, message):
    if not ok: raise ValueError(message)

def pin(path, blob):
    data=path.read_bytes()
    require(hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==blob, "Blob differs: "+str(path))
    return json.loads(data)

def apply_record(old, row):
    require(m.sha(old)==row["old_sha256"], "Original record hash")
    parts=[]; cursor=0; reverse=[]; delta=0
    for x in row["delta"]:
        p=x["offset"]; src=bytes.fromhex(x["old_hex"]); new=bytes.fromhex(x["new_hex"])
        require(cursor<=p and old[p:p+len(src)]==src, "Record delta source")
        require(p+delta==x["patched_offset"], "Relocation mismatch")
        parts.extend((old[cursor:p],new));reverse.append((p+delta,src,new))
        cursor=p+len(src);delta+=len(new)-len(src)
    result=b"".join(parts)+old[cursor:]
    require(m.sha(result)==row["new_sha256"],"Patched record hash")
    restored=result
    for p,src,new in reversed(reverse):
        require(restored[p:p+len(new)]==new,"Reverse mismatch")
        restored=restored[:p]+src+restored[p+len(new):]
    require(restored==old,"Reverse record")
    return result

def event101(pack, plan, qa, font):
    n.font=font
    name=plan["resource"]; i=plan["record"]
    talk=n.unpack(pack)[name];h,_,old=n.rec(talk,i)
    require(h[1]==101 and m.sha(old)==qa["source_record_sha256"],"Event 101 conflict: original record required")
    cursor=0;parts=[];deltas=[];page_count=0;delta=0
    for x in plan["groups"]:
        p=x["offset"]; src=b"".join(b"\x01"+v.encode("cp932")+b"\x00" for v in x["jp"]);e=p+len(src)
        require(cursor<=p and old[p:e]==src and old[e]==x["terminal"],"Group fingerprint")
        pages=n.layout(x["es"],1)
        require(x["terminal"] in (2,3) or len(pages)==1,"Unverified terminal")
        new=n.encode_pages(pages);parts.extend((old[cursor:p],new));deltas.append((p+delta,src,new))
        cursor=e;delta+=len(new)-len(src);page_count+=len(pages)
    result=b"".join(parts)+old[cursor:]
    require(page_count==42 and m.sha(result)==qa["patched_record_sha256"],"Historical event mismatch")
    reverse=result
    for p,src,new in reversed(deltas):
        require(reverse[p:p+len(new)]==new,"Reverse group")
        reverse=reverse[:p]+src+reverse[p+len(new):]
    require(reverse==old,"Reverse event")
    newtalk=n.rebuild_talk(talk,{i:result});newpack=n.rebuild_pack(pack,{name:newtalk})
    require(n.rebuild_talk(newtalk,{i:old})==talk and n.rebuild_pack(newpack,{name:talk})==pack,"Reverse pack")
    return newpack

def main():
    require(__debug__,"Do not run Python -O")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("iso",type=pathlib.Path);p.add_argument("dlc",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    require(not a.output.exists() and m.file_sha(a.iso)==m.ISO_SHA,"Source ISO or output invalid")
    q=pin(n.HERE/"NARRATIVE_QA.json","f060029e31e93272bacc30a1f1329c2a6ee2b4d4")
    deltas=pin(n.HERE/"RECORD_DELTAS.json","e706df3412bcd233e6d6bed0853566157d9cc692")
    ep=HERE.parent/"v92_p05_event101_layout"
    plan=pin(ep/"EVENT101_PLAN.json","7f701d7b97b9bde0630e3bd44d7778bb98e424f1")
    eqa=pin(ep/"QA_EVENT101.json","0397de016b73cf6cea4ee1d0d71d83a83022e7c5")
    start,se,rows=m.extract_iso(a.iso);pe=next(x for x in rows if x[0].endswith("/SCRIPTPACK.DAT"))
    with a.iso.open("rb") as f:f.seek(pe[1]*2048);pack=f.read(pe[2])
    sources={"base":start};eds={}
    for lo,hi,hs,he,*_ in m.VARIANTS:
        name=f"dlc{lo:02d}";b=(a.dlc/f"DL_JP_{lo:02d}.EDAT").read_bytes()
        require(all(m.sha((a.dlc/f"DL_JP_{i:02d}.EDAT").read_bytes())==he for i in range(lo,hi)),"Original EDAT mismatch")
        _,o,z,_=m.edat_entries(b)["start_jp.lzs"];sources[name]=b[o:o+z];eds[name]=b
        require(m.sha(sources[name])==hs,"Original DLC START mismatch")
    pb=(a.dlc/"PARAM.PBP").read_bytes();require(m.sha(pb)==m.PBP_SHA,"Original PARAM.PBP mismatch")
    raw={"pack":pack,**{k:m.decode(v) for k,v in sources.items()}}
    members={k:(n.unpack(v) if k=="pack" else m.assets(v)) for k,v in raw.items()}
    changes=collections.defaultdict(lambda:collections.defaultdict(dict))
    for row in deltas["entries"]:
        if row["status"]!="compiled":continue
        ev=int(row["key"].split("|")[1])
        for label,name,i,off in row["copies"]:
            h,o,old=n.rec(members[label][name],i)
            require(h[1]==ev and o==off and i not in changes[label][name],"Physical record conflict")
            changes[label][name][i]=apply_record(old,row)
    require(sum(len(v) for d in changes.values() for v in d.values())==100,"Physical inventory")
    narrative={}
    for label,b in raw.items():
        require(m.sha(b)==q["archives"][label]["source_sha256"],"Archive input mismatch")
        ch={name:n.rebuild_talk(members[label][name],v) for name,v in changes[label].items()}
        rebuild=n.rebuild_pack if label=="pack" else m.rebuild
        z=rebuild(b,ch)
        require(m.sha(z)==q["archives"][label]["patched_sha256"],"Narrative archive hash: "+label)
        narrative[label]=z
    recipe=json.loads((n.OLD/"font_recipe.json").read_text())
    font=m.patch_font(members["base"],recipe)
    pack2=event101(narrative["pack"],plan,eqa,font)
    require(m.sha(pack2)=="c79336281c044f656b60484906bcab4e4024f698ef05ac58efd5de088b92e4ab","Combined pack hash")
    a.output.mkdir();(a.output/"DLC").mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        exe=pathlib.Path(tmp)/"compress"
        subprocess.run(["g++","-O3","-std=c++17",str(n.S02/"compress.cpp"),"-o",str(exe)],check=True)
        compressed={}
        for label,src in sources.items():
            z=m.rebuild(narrative[label],m.patch_font(members[label],recipe))
            c=m.encode(src,z,exe);n.s02.guard(c);require(m.decode(c)==z,"LZS roundtrip");compressed[label]=c
    qa=n.relocate_many(a.iso,a.output/"V93_U03_PARTIAL.iso",{pe[0]:pack2,se[0]:compressed["base"]})
    require(qa["sha256"]=="62f213666fb0d9a2c2672f68e86fe3310ef30a9b6286165bd4b74b906c8dd52e","Partial ISO hash mismatch")
    for lo,hi,*_ in m.VARIANTS:
        k=f"dlc{lo:02d}";z=m.edat_replace(eds[k],compressed[k])
        for i in range(lo,hi):(a.output/"DLC"/f"DL_JP_{i:02d}.EDAT").write_bytes(z)
    (a.output/"DLC"/"PARAM.PBP").write_bytes(pb)
    (a.output/"QA.json").write_text(json.dumps({"scope":"partial narrative + font; no system/ANM","iso":qa,"runtime_certified":False},indent=2)+"\n")
if __name__=="__main__":main()
