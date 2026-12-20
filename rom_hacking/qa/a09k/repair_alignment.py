#!/usr/bin/env python3
"""A09K native alignment repair; all changed narrative bytes retained."""
import sys,mmap,struct,hashlib,shutil,json,zipfile
from pathlib import Path
sys.path.insert(0,'../a09d');sys.path.insert(0,'..')
from native_b import start,dec,nis,lzs_replay
from inspect_iso import tree
from fix_narrative import dir_positions,nis_replace,recs
sha=lambda b:hashlib.sha256(b).hexdigest()
def offsets(raw):
 p=16+32*struct.unpack_from('<I',raw)[0]
 result={}
 for k,b in start(raw):
  result[k]=(p,len(b));p+=len(b)
 return result
def align_start(before,after):
 a=dec(before);b=dec(after);x=dict(start(a));y=dict(start(b))
 assert list(x)==list(y) and [k for k in x if x[k]!=y[k]]==['talk00.dat']
 old,new=x['talk00.dat'],y['talk00.dat']; size=len(old)
 assert size%16==0 and len(new)<size and old.endswith(b'\0') and new.endswith(b'\0')
 pad=size-len(new)
 # Restore the exact prior physical archive layout. These appended NULs are
 # padding following the already terminated final record, not dialogue edits.
 z=new+b'\0'*pad
 q=bytearray(a);p,n=offsets(a)['talk00.dat'];q[p:p+n]=z;q=bytes(q)
 assert offsets(a)==offsets(q)
 assert dict(start(q))=={**y,'talk00.dat':z}
 assert q[:p]==a[:p] and q[p+n:]==a[p+n:]
 rs=recs(new);rt=recs(z);assert rs[:-1]==rt[:-1] and rs[-1][2]+b'\0'*pad==rt[-1][2]
 packed=lzs_replay(before,q);assert dec(packed)==q
 return packed,dict(pad=pad,packed_size=len(packed),before=offsets(b),after=offsets(q),prior=offsets(a),unaligned_before=[k for k,(p,n) in offsets(b).items() if p%16],unaligned_after=[k for k,(p,n) in offsets(q).items() if p%16],all_other_members_byte_identical=True)
def iso_main():
 k='/PSP_GAME/USRDIR/START_JP.LZS'
 with open('A09I.iso','rb') as fi,open('A09J.iso','rb') as fj,mmap.mmap(fi.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(fj.fileno(),0,access=mmap.ACCESS_READ) as b:
  ti=tree(a);tj=tree(b);o,n=ti[k];be=a[o:o+n];p,m=tj[k];af=b[p:p+m]
  packed,info=align_start(be,af)
  end=min([z for z,s in tj.values() if z>p]+[len(b)]);assert len(packed)<=end-p
  dst=Path('A09K.iso');shutil.copyfile('A09J.iso',dst)
  with dst.open('r+b') as f:
   f.seek(p);f.write(packed);f.write(b'\0'*max(0,m-len(packed)))
   f.seek(dir_positions(b)[k]+10);f.write(struct.pack('<I',len(packed))+struct.pack('>I',len(packed)))
  with dst.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as q:
   tk=tree(q)
   d=[name for name,(p,n) in tk.items() if q[p:p+n]!=b[tj[name][0]:sum(tj[name])]]
   assert d==[k],d
   assert q[tk[k][0]:sum(tk[k])]==packed
   info.update(iso_sha256=sha(q),A09J_sha256=sha(b),modified_iso_members=d)
  Path('QA_ALIGNMENT.json').write_text(json.dumps(info,indent=2))
  print('PASS ISO',info['pad'],len(info['unaligned_before']),len(info['unaligned_after']),info['iso_sha256'],flush=True)
if __name__=='__main__':iso_main()
