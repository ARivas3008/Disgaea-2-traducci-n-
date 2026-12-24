"""Build cumulative JP -> A09AA from the exact user's A09Z delta and base ISO.
Only two existing ISO members are altered; all other source/COPY mappings preserved."""
from pathlib import Path
from probe import Virtual
from vcdiff import V
from fix_visual_audio import visual,audio,sha
import hashlib,mmap,json,sys
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
BASE='612f0ec115f7dce648814822e91135e18540aaa41cb54d745dcc67c28ccce83e'
PATCH='da907679b9dcbc80758dc8f0969207301b32e45a377ee2c241790cc381bb3478'
def main(src,old,out,candidate):
 with src.open('rb') as f,old.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  assert sha(s)==JP and sha(d)==PATCH
  v=Virtual(d,s);tree=v.tree();paths=['/PSP_GAME/SYSDIR/EBOOT.BIN','/PSP_GAME/USRDIR/START_VM_JP.LZS']
  replacements=[];report={}
  for path,fix,key in zip(paths,(audio,visual),('audio_defaults','visual')):
   o,n=tree[path];oldraw=v.read(o,n);new,r=fix(oldraw);assert len(new)==n;report[key]=r
   if key=='audio_defaults':
    a=None
    for i,(x,y) in enumerate(zip(oldraw,new)):
     if x!=y and a is None:a=i
     if x==y and a is not None:replacements.append((o+a,new[a:i]));a=None
    if a is not None:replacements.append((o+a,new[a:]))
   else:replacements.append((o,new))
  replacements.sort()
  h0=hashlib.sha256();h1=hashlib.sha256();si=pi=0
  with out.open('wb') as w,candidate.open('wb') as c:
   w.write(bytes.fromhex('d6c3c40000'))
   for win in range(0,v.size,4*1024*1024):
    end=min(v.size,win+4*1024*1024);pos=win;parts=[]
    while pos<end:
     while pi<len(replacements) and replacements[pi][0]+len(replacements[pi][1])<=pos:pi+=1
     while v.sp[si][0]+v.sp[si][1]<=pos:si+=1
     q,k,dp,sr=v.sp[si]
     if pi<len(replacements) and replacements[pi][0]<=pos:
      po,pb=replacements[pi];e=min(end,po+len(pb),q+k);data=pb[pos-po:e-po];source=None
     else:
      e=min(end,q+k,replacements[pi][0] if pi<len(replacements) else v.size);source=None if sr is None else sr+pos-q;data=d[dp+pos-q:dp+e-q] if dp is not None else None
     ln=e-pos;assert ln>0;h0.update(d[dp+pos-q:dp+e-q] if dp is not None else s[sr+pos-q:sr+e-q]);actual=data if source is None else s[source:source+ln];h1.update(actual);c.write(actual);parts.append((source,ln,data));pos=e
    copies=[(off,n) for off,n,data in parts if off is not None];sp=min((off for off,n in copies),default=0);sn=max((off+n for off,n in copies),default=0)-sp;dat=bytearray();ins=bytearray();adr=bytearray()
    for off,n,data in parts:
     if off is None:dat.extend(data);ins.extend(b'\x01'+V(n))
     else:ins.extend(b'\x13'+V(n));adr.extend(V(off-sp))
    body=V(end-win)+b'\0'+V(len(dat))+V(len(ins))+V(len(adr))+dat+ins+adr;w.write((b'\x01'+V(sn)+V(sp) if copies else b'\0')+V(len(body))+body)
  assert h0.hexdigest()==BASE
  with out.open('rb') as z,mmap.mmap(z.fileno(),0,access=mmap.ACCESS_READ) as b:
   nv=Virtual(b,s);assert nv.size==v.size and nv.tree()==tree
   h=hashlib.sha256()
   for q,k,dp,sr in nv.sp:h.update(b[dp:dp+k] if dp is not None else s[sr:sr+k])
   assert h.hexdigest()==h1.hexdigest()
   preserved={}
   for path in tree:
    if 'SOUND_' in path:
     o,n=tree[path];oldhash=sha(v.read(o,n));newhash=sha(nv.read(o,n));assert oldhash==newhash;preserved[path]=newhash
   report.update({'source_iso_sha256':JP,'base_iso_sha256':BASE,'target_iso_sha256':h.hexdigest(),'patch_sha256':sha(b),'patch_bytes':len(b),'target_bytes':nv.size,'iso_tree_identical':True,'changed_iso_members':paths,'sound_banks_preserved':preserved,'patch_filename':out.name})
  Path('QA_A09AA.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
