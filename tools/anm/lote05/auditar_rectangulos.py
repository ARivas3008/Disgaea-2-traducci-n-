#!/usr/bin/env python3
"""Audit rectangle/texture/CLUT candidates. Hypotheses only, not motor semantics."""
import argparse,csv,struct,sys,hashlib,json
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from extraer_atlas import resources,blocks,extract
SOURCE="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
def audit(iso,out):
    with iso.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=SOURCE: raise ValueError("ISO incompatible")
    counts=Counter()
    with iso.open("rb") as f,out.open("w",encoding="utf-8",newline="") as g:
        w=csv.writer(g,delimiter="\t",lineterminator="\n")
        w.writerow(["pack","index","member","block","rect","x","y","w","h","flag","aux","hyp_texture","hyp_clut","fitting_textures","candidate_count","hyp_valid","candidate_pairs_up_to_32"])
        for pack,j,nm,data in resources(f):
            for k,off,b in blocks(data):
                ps,pls=extract(b);o=struct.unpack_from("<10I",b,20)
                for ri,r in enumerate(struct.iter_unpack("<8H",b[o[5]:o[6]])):
                    flag,aux,x,y,rw,rh,t,c=r
                    if not rw or not rh: counts["empty"]+=1;continue
                    counts["nonempty"]+=1
                    fits=[i for i,(_,tw,th,bit,sw,raw) in enumerate(pls) if x+rw<=tw and y+rh<=th]
                    bank=flag&255;possible=[]
                    for ti in fits:
                        bits=pls[ti][3]
                        for pi,(_,pa) in enumerate(ps):
                            if bits==4 and bank*64+64<=len(pa):possible.append((ti,pi,bank))
                            if bits==8 and len(pa)>=1024:possible.append((ti,pi,0))
                    counts["no_candidate" if not possible else "unique_candidate" if len(possible)==1 else "ambiguous_candidate"]+=1
                    hyp=(t,c,bank if t<len(pls) and pls[t][3]==4 else 0)
                    valid=hyp in possible
                    counts["last_pair_valid" if valid else "last_pair_invalid"]+=1
                    w.writerow((pack,j,nm,k,ri,x,y,rw,rh,flag,aux,t,c,len(fits),len(possible),int(valid),";".join(f"{a}:{b}:{c}" for a,b,c in possible) if len(possible)<=32 else ""))
    return counts
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("iso",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();print(json.dumps(audit(a.iso,a.output),indent=2))
