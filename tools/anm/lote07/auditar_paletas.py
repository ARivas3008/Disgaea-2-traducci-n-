#!/usr/bin/env python3
"""Audit all local candidate CLUT banks, not the runtime palette semantics."""
import argparse,csv,hashlib,sys
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import extraer_atlas as ea
def sha7(b):return hashlib.sha256(b).hexdigest()
def tsv7(path,header,rows):
 with path.open('w',encoding='utf-8',newline='') as fh:
  w=csv.writer(fh,delimiter='\t',lineterminator='\n');w.writerow(header);w.writerows(rows)
def audit_variants7(iso):
  pairs=[];uniq={};planemap=defaultdict(set);counts=Counter()
  with iso.open('rb') as fh:
   for pack,j,nm,y in ea.resources(fh):
    for k,p,b in ea.blocks(y):
     ps,ts=ea.extract(b)
     for ti,(off,w,h,bit,sw,raw) in enumerate(ts):
      v=ea.indices(raw,w,h,bit,sw)
      k0=(pack,str(j),nm,str(k),str(ti));a=atlaslookup[k0]
      ih=sha7(v.tobytes());assert ih==a['sha_indices']
      hist=np.bincount(v.ravel(),minlength=1<<bit)
      used=np.flatnonzero(hist);sz=4*(1<<bit)
      counts['planes']+=1
      for pi,(_,pbytes) in enumerate(ps):
       for bi in range(len(pbytes)//sz):
        pal=np.frombuffer(pbytes[bi*sz:(bi+1)*sz],np.uint8).reshape(-1,4)
        ph=sha7(pal.tobytes());pairkey=(w,h,bit,ih,ph)
        if pairkey not in uniq:
         # canonical RGBA, zero hidden RGB; exact rendered hash on original source
         pp=pal.copy();pp[pp[:,3]==0,:3]=0
         rgba=pp[v];rh=sha7(rgba.tobytes());ah=sha7(rgba[...,3].tobytes())
         vis=int(hist[pal[:,3]>0].sum());opaque=int(hist[pal[:,3]==255].sum())
         colors=len(np.unique(pp[used],axis=0));viscols=len(np.unique(pp[used][pp[used,3]>0],axis=0))
         uniq[pairkey]=(rh,ah,vis,opaque,colors,viscols)
        rh,ah,vis,opaque,colors,viscols=uniq[pairkey]
        planemap[(w,h,bit,ih)].add((rh,ah,vis,opaque))
        pairs.append((pack,j,nm,k,ti,pi,bi,w,h,bit,ih,ph,rh,ah,vis,opaque,colors,viscols))
  return pairs,uniq,planemap,counts
def write_variants7(out,pairs,uniq,pmap):
 tsv7(out/'PALETAS_OCURRENCIAS.tsv',['pack','index','member','block','plane','clut_table','bank','w','h','bits','sha_indices','sha_clut_bank','sha_rgba_visible','sha_alpha','visible_pixels','opaque_pixels','used_rgba','visible_colors'],pairs)
 tsv7(out/'PALETAS_UNICAS.tsv',['w','h','bits','sha_indices','sha_clut_bank','sha_rgba_visible','sha_alpha','visible_pixels','opaque_pixels','used_rgba','visible_colors'],[(*k,*v) for k,v in sorted(uniq.items())])
 tsv7(out/'PLANOS_VARIANTES.tsv',['w','h','bits','sha_indices','visible_variants','alpha_variants','visible_pixels_min','visible_pixels_max'],[(*k,len({r[0] for r in v}),len({r[1] for r in v}),min(r[2] for r in v),max(r[2] for r in v)) for k,v in sorted(pmap.items())])

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("iso",type=Path)
    p.add_argument("atlas",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    with a.iso.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()=="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
    with a.atlas.open(encoding="utf-8",newline="") as f:
        atlaslookup={(r["pack"],r["index"],r["member"],r["block"],r["plane"]):r for r in csv.DictReader(f,delimiter="\t")}
    a.output.mkdir(exist_ok=True)
    pairs,uniq,pm,counts=audit_variants7(a.iso)
    write_variants7(a.output,pairs,uniq,pm)
    print("planes",counts["planes"],"bank occurrences",len(pairs),"unique pairs",len(uniq),"unique planes",len(pm))
