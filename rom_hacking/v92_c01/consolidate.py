#!/usr/bin/env python3
"""Merge four independently rebuilt SCRIPTPACK resources by native record ID.
Never concatenate archives or copy stale offsets. Exact input/output hashes."""
import argparse,collections,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"v92_p05"))
import batch_npc as b
pn=b.pn
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("p06",type=Path);p.add_argument("p06b",type=Path)
    p.add_argument("event101",type=Path);p.add_argument("p07a",type=Path)
    p.add_argument("output",type=Path);p.add_argument("--allow-experimental",action="store_true")
    a=p.parse_args()
    b.req(a.allow_experimental,"Explicit experimental opt-in required")
    paths=[getattr(a,k).resolve() for k in ("original","p06","p06b","event101","p07a","output")]
    b.req(len(paths)==len(set(paths)) and not a.output.exists(),"Use distinct new output")
    q=json.loads((HERE/"QA.json").read_text(encoding="utf8"))
    src=a.original.read_bytes();b.req(b.sha(src)==q["source_sha256"],"Wrong original")
    originals=pn.unpack_pack(src);changes=collections.defaultdict(dict)
    for k in ("p06","p06b","event101","p07a"):
        patch=getattr(a,k).read_bytes()
        b.req(b.sha(patch)==q["inputs"][k]["sha256"],"Wrong independent pack "+k)
        members=pn.unpack_pack(patch);b.req(members.keys()==originals.keys(),"Different directory")
        oldrows=pn.pack_rows(src);newrows=pn.pack_rows(patch)
        b.req([(n,aux) for _,n,_,_,aux in oldrows]==[(n,aux) for _,n,_,_,aux in newrows],"Directory metadata differs")
        count=0
        for n,old in originals.items():
            new=members[n]
            if old==new:continue
            b.req(n.startswith("talk") and n.endswith("_jp.dat"),"Unexpected non-TALK change")
            N=struct.unpack_from("<I",old)[0]
            b.req(struct.unpack_from("<I",new)[0]==N,"Different record count")
            base=8+32*N
            first=struct.unpack_from("<I",old,8)[0]
            b.req(old[:8]==new[:8] and struct.unpack_from("<I",new,8)[0]==first and old[base:base+first]==new[base:base+first],"TALK header or leading bytes differ")
            for i in range(N):
                h,_,x=pn.talk_record(old,i);hh,_,y=pn.talk_record(new,i)
                b.req(h[1:]==hh[1:],"Record metadata changed")
                if x==y:continue
                b.req(i not in changes[n],"Overlapping change "+n+":"+str(i))
                changes[n][i]=y;count+=1
        b.req(count==q["inputs"][k]["records"],"Input coverage mismatch "+k)
    b.req(sum(map(len,changes.values()))==q["records_modified"] and len(changes)==q["talk_files"],"Combined coverage mismatch")
    nt={n:b.rebuild_talk(originals[n],r) for n,r in changes.items()}
    out=b.rebuild_pack(src,nt)
    b.req(len(out)==q["output_bytes"] and b.sha(out)==q["output_sha256"],"Combined hash differs")
    b.req(sum(struct.unpack_from("<I",originals[n])[0] for n in nt)-sum(map(len,changes.values()))==q["other_records_unchanged"],"Unchanged count")
    a.output.write_bytes(out)
    print(json.dumps({"version":"V92-C01","records":q["records_modified"],"sha256":b.sha(out),"bytes":len(out),"runtime_certified":False},indent=2))
if __name__=="__main__":main()
