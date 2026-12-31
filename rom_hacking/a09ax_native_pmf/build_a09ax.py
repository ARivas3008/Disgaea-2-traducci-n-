#!/usr/bin/env python3
"""Overlay only changed video sectors on cumulative A09AU VCDIFF. Verify whole target against ISO."""
import sys,bisect,mmap,json,hashlib,pathlib
W=pathlib.Path(__file__).resolve().parent.parent;P=W/'video_qa';sys.path.insert(0,str(W))
from iso9660 import iso_files
from compose import encode_window
from vcdiff import windows
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 src=W/'JP.iso';parent=W/'A09AU.iso';target=W/'A09AX.iso';delta=W/'out/Disgaea2_RC13D_P21_A09AU_FULL_ISO_Experimental.xdelta'
 result=W/'out/Disgaea2_RC13D_P21_A09AX_FULL_ISO_Experimental.xdelta';d=delta.read_bytes()
 assert sha(d)=='b5bc038333996c869c7ef456d37366035819e9a1e144272611025a8d42adfac4'
 with src.open('rb') as f,parent.open('rb') as g,target.open('rb') as k,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as j,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(k.fileno(),0,access=mmap.ACCESS_READ) as b:
  assert sha(j)=='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
  assert sha(a)=='150eb99fc3b8c5769500f385a88023ca2d0ae9ffeacf1812fe52575467baff14'
  assert sha(b)=='28a74342a8a9513ad6cd062f556241c1387de4a1a8eb222296d053e65e5d7f07'
  files=iso_files(a);assert files==iso_files(b);ranges=[]
  for name,(offset,size) in files.items():
   if not name.endswith('.PMF') or 'MOV00' in name or 'ICON1' in name:continue
   for p in range(offset,offset+size,2048):
    if a[p:p+2048]!=b[p:p+2048]:
     if ranges and ranges[-1][1]==p:ranges[-1]=(ranges[-1][0],p+2048)
     else:ranges.append((p,p+2048))
  ranges.sort();ends=[y for x,y in ranges];out=bytearray(d[:5])
  for win in windows(d):
   parts=[]
   for t,n,o,s in win:
    cur=t;end=t+n
    def old(x,y):
     if x<y:parts.append(('add',y-x,d[o+x-t:o+y-t]) if o is not None else ('copy',y-x,s+x-t))
    for i in range(bisect.bisect_right(ends,cur),len(ranges)):
     x,y=ranges[i]
     if x>=end:break
     l=max(x,cur);r=min(y,end);old(cur,l);parts.append(('add',r-l,b[l:r]));cur=r
    old(cur,end)
   out+=encode_window(parts)
  h=hashlib.sha256();pos=0
  for win in windows(out):
   for t,n,o,s in win:
    assert t==pos;v=out[o:o+n] if o is not None else j[s:s+n];assert v==b[t:t+n],(t,n);h.update(v);pos+=n
  assert pos==len(b) and h.hexdigest()==sha(b)
  result.write_bytes(out)
  report={'source_sha256':sha(j),'parent_iso_sha256':sha(a),'target_iso_sha256':sha(b),'patch_sha256':sha(out),'size':len(out),'target_size':pos,'verified_all_target_bytes':True,'DLC_unchanged':True,'intro_and_icon_unchanged':True,'changed_video_sector_bytes':sum(y-x for x,y in ranges)}
  (P/'A09AX_PATCH_QA.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
