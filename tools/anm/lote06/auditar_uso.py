#!/usr/bin/env python3
"""Generate the ANM06 rectangle-reference audit from original ISO and ANM05 TSV."""
import argparse, csv, hashlib, struct, sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from extraer_atlas import resources, blocks
SOURCE="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
def audit(iso, previous, out):
    out.mkdir(parents=True,exist_ok=True)
    with iso.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=SOURCE:
            raise ValueError("ISO incompatible")
    fields=["pack","index","member","block","rect","composition_refs","frame_slice_refs","nonempty"]
    bykey={};counts=Counter()
    with iso.open("rb") as f,(out/"USO_RECTANGULOS.tsv").open("w",encoding="utf-8",newline="") as g,(out/"BLOQUES.tsv").open("w",encoding="utf-8",newline="") as h:
        w=csv.writer(g,delimiter="\t",lineterminator="\n");w.writerow(fields)
        v=csv.writer(h,delimiter="\t",lineterminator="\n");v.writerow(["pack","index","member","block","rectangles","composition","frames","rects_referenced","rects_in_frame_slice"])
        for pk,j,nm,y in resources(f):
            for k,p,b in blocks(y):
                o=struct.unpack_from("<10I",b,20)
                rs=list(struct.iter_unpack("<8H",b[o[5]:o[6]]))
                cs=list(struct.iter_unpack("<6H",b[o[2]:o[3]]))
                fs=list(struct.iter_unpack("<6H",b[o[1]:o[2]]))
                use=Counter(c[0] for c in cs);framed=Counter()
                for fr in fs:
                    if fr[0]!=65535:
                        if fr[0]+fr[1]>len(cs):raise ValueError("frame slice")
                        framed.update(c[0] for c in cs[fr[0]:fr[0]+fr[1]])
                for ri,r in enumerate(rs):
                    key=(pk,str(j),nm,str(k),str(ri))
                    vals=(use[ri],framed[ri],int(bool(r[4] and r[5])))
                    if key in bykey:raise ValueError("duplicate key")
                    bykey[key]=vals;w.writerow((*key,*vals))
                v.writerow((pk,j,nm,k,len(rs),len(cs),len(fs),len(use),len(framed)))
    with previous.open(encoding="utf-8",newline="") as f,(out/"EXCEPCIONES.tsv").open("w",encoding="utf-8",newline="") as g:
        r=csv.DictReader(f,delimiter="\t");w=csv.DictWriter(g,fieldnames=r.fieldnames+fields[-3:]+["clasificacion"],delimiter="\t",lineterminator="\n");w.writeheader()
        seen=set()
        for row in r:
            key=tuple(row[x] for x in fields[:5])
            if key in seen:raise ValueError("duplicate previous key")
            seen.add(key);vals=bykey[key]
            if not vals[-1]:raise ValueError("empty in previous")
            counts["nonempty"]+=1
            if row["hyp_valid"]=="1":
                counts["compatible"]+=1;continue
            n=int(row["candidate_count"])
            label="SIN_CANDIDATO_LOCAL" if n==0 else "ALTERNATIVA_UNICA_NO_CERTIFICADA" if n==1 else "AMBIGUO"
            row.update(zip(fields[-3:],vals));row["clasificacion"]=label
            w.writerow(row);counts[label]+=1
        if len(seen)!=sum(v[-1] for v in bykey.values()):raise ValueError("incomplete previous")
    return counts
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("iso",type=Path);p.add_argument("previous",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();print(audit(a.iso,a.previous,a.output))
