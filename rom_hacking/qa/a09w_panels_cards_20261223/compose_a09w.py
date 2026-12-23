"""Cumulative JP -> A09W using the user's previously supplied JP -> A09V VCDIFF."""
from pathlib import Path
from probe import Virtual
from vcdiff import V
import hashlib,mmap,json,struct,sys
from fix_panels import build
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55';BASE='6a32df5cf998c75bcba915d0705856b32152a36c19ee022e1f0bbe3c0553b836';PATCH='4513d6b9ec0f121001d5e630b9c6562c50ea18cb5d5077e82106eb431f8c1650'
sha=lambda b:hashlib.sha256(b).hexdigest()
def main(src,old,out):
 with src.open('rb') as f,old.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  assert sha(s)==JP and sha(d)==PATCH;v=Virtual(d,s);tree=v.tree();o,n=tree['/PSP_GAME/SYSDIR/EBOOT.BIN'];base=v.read(o,n);new,report=build(base,Path("senator.dat").read_bytes(),Path("InProgramTxtDB.dat").read_bytes());assert len(new)==n
  # Keep all unchanged COPY references. Substitute only actual changed byte intervals.
  spans=[];a=None
  for i,(x,y) in enumerate(zip(base,new)):
   if x!=y and a is None:a=i
   if x==y and a is not None:spans.append((o+a,new[a:i]));a=None
  if a is not None:spans.append((o+a,new[a:]))
  # Coalesce nearby changes to reduce instruction overhead, bounded to the EBOOT.
  merged=[]
  for a,b in spans:
   if merged and a-merged[-1][0]-len(merged[-1][1])<64:
    c,z=merged[-1];merged[-1]=(c,new[c-o:a-o+len(b)])
   else:merged.append((a,b))
  h0=hashlib.sha256();h1=hashlib.sha256();si=pi=0
  with out.open('wb') as w:
   w.write(bytes.fromhex('d6c3c40000'))
   for win in range(0,v.size,4*1024*1024):
    end=min(v.size,win+4*1024*1024);pos=win;parts=[]
    while pos<end:
     while pi<len(merged) and merged[pi][0]+len(merged[pi][1])<=pos:pi+=1
     while v.sp[si][0]+v.sp[si][1]<=pos:si+=1
     q,k,dp,sr=v.sp[si]
     if pi<len(merged) and merged[pi][0]<=pos:
      po,pb=merged[pi];e=min(end,po+len(pb),q+k);data=pb[pos-po:e-po];source=None
     else:
      e=min(end,q+k,merged[pi][0] if pi<len(merged) else v.size);source=None if sr is None else sr+pos-q;data=d[dp+pos-q:dp+e-q] if dp is not None else None
     ln=e-pos;assert ln>0;h0.update(d[dp+pos-q:dp+e-q] if dp is not None else s[sr+pos-q:sr+e-q]);h1.update(data if source is None else s[source:source+ln]);parts.append((source,ln,data));pos=e
    copies=[(off,n) for off,n,data in parts if off is not None];sp=min((off for off,n in copies),default=0);sn=max((off+n for off,n in copies),default=0)-sp;dat=bytearray();ins=bytearray();adr=bytearray()
    for off,n,data in parts:
     if off is None:dat.extend(data);ins.extend(b'\x01'+V(n))
     else:ins.extend(b'\x13'+V(n));adr.extend(V(off-sp))
    body=V(end-win)+b'\0'+V(len(dat))+V(len(ins))+V(len(adr))+dat+ins+adr;w.write((b'\x01'+V(sn)+V(sp) if copies else b'\0')+V(len(body))+body)
  assert h0.hexdigest()==BASE
  with out.open('rb') as z,mmap.mmap(z.fileno(),0,access=mmap.ACCESS_READ) as b:
   nv=Virtual(b,s);assert nv.size==v.size
   assert nv.tree()==tree and nv.read(o,len(new))==new
   h=hashlib.sha256()
   for q,k,dp,sr in nv.sp:h.update(b[dp:dp+k] if dp is not None else s[sr:sr+k])
   assert h.hexdigest()==h1.hexdigest()
   report.update({'source_iso_sha256':JP,'base_iso_sha256':BASE,'target_iso_sha256':h.hexdigest(),'patch_sha256':sha(b),'patch_bytes':len(b),'target_bytes':nv.size,'iso_tree_identical':True,'changed_iso_members':['/PSP_GAME/SYSDIR/EBOOT.BIN'],'diff_ranges':len(merged),'patch_filename':out.name})
  Path('QA_A09W.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))


