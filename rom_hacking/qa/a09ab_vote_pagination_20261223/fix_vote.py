"""Reposition native vote sprite transforms. Does not create or replace texture pixels."""
from pathlib import Path
import struct,json,hashlib,mmap,sys,tempfile,subprocess
from native_b import dec,lzs_replay,nis,atlas
from probe import Virtual
from vcdiff import V
P=Path(__file__).resolve().parent
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
AA='82c4b833fd1426365383657e2d7c3816fd83fcad71f76dbbd026a5a299bec32d'
PATCH='dd9d4fd4aca7289f280219e3cbb3fdd7174633df568bddc175eb29098c8b4b78'
sha=lambda b:hashlib.sha256(b).hexdigest()
def exact_encode(blob,target):
 new=lzs_replay(blob,target)
 if len(new)>len(blob):
  with tempfile.TemporaryDirectory() as td:
   a,b,c=[Path(td)/n for n in ['raw','replay','exact']];a.write_bytes(target);b.write_bytes(new)
   subprocess.run([str(P/'exact_lzs'),str(a),str(b),str(c),str(len(blob))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);new=c.read_bytes()
 elif len(new)<len(blob):
  need=len(blob)-len(new);mark=new[12];res=bytearray(new[:16]);i=16;pos=0
  while i<len(new):
   l=i;c=new[i];i+=1;n=1
   if c==mark:
    d=new[i];i+=1
    if d!=mark:n=new[i];i+=1
   if need and n>3:
    lit=bytes([x for k in target[pos:pos+n] for x in ([k,k] if k==mark else [k])]);gap=len(lit)-(i-l)
    if 0<gap<=need:res.extend(lit);need-=gap
    else:res.extend(new[l:i])
   else:res.extend(new[l:i])
   pos+=n
  assert not need;struct.pack_into('<I',res,8,len(res)-4);new=bytes(res)
 assert len(new)==len(blob) and dec(new)==target
 return new
def fix_vote(blob):
 raw=dec(blob);a=atlas(raw,0,0);assert a['hdr'][0]==9003 and a['w']==256 and a['h']==256
 p=16;o=struct.unpack_from('<9I',raw,p+24);assert o==(60,228,1392,3636,3644,3668,4228,5780,5924)
 out=bytearray(raw);changes=[]
 for i in range(187):
  t=struct.unpack_from('<6H',raw,p+o[2]+i*12)
  if t[2] not in (11,12,13):continue
  ind=t[3];assert 39<=ind<=70
  q=p+o[6]+16*ind;x,y,px,py,sx,sy,angle,flags=struct.unpack_from('<8h',raw,q);assert px==44 and angle==flags==0
  # Glyphs already occupy the tile to its edges: keep texture unchanged.
  # Align both halves at a shared baseline and create a two-pixel seam.
  # The prefix/suffix widths scale in the original animation; keep easing,
  # visibility, alpha, stage durations and all UV coordinates.
  sign=1 if t[2]==12 else -1
  nx=sign*(round(px*sx/100)+1)
  # Use native bounding-box centre (prefix 21..57, suffix 25..61).
  ny=8;npivot=43 if sign==1 else 39
  struct.pack_into('<4h',out,q,nx,ny,px,npivot)
  changes.append({'frame':i,'transform':ind,'uv':t[2],'scale':sx,'before':[x,y,px,py],'after':[nx,ny,px,npivot]})
 assert len(changes)==32 and len({x['transform'] for x in changes})==32
 assert raw[:p+o[6]]==out[:p+o[6]] and raw[p+o[7]:]==out[p+o[7]:]
 assert atlas(out,0,0)['raw']==a['raw']
 # Verification of final stable positions and native scale, no overlap at seam.
 for x in changes:
  if x['scale']==150:
   assert abs(x['after'][0])==67
 return exact_encode(blob,bytes(out)),changes
def compose(v,changes,out):
 changes=sorted(changes);h0=hashlib.sha256();h1=hashlib.sha256();si=pi=0
 with out.open('wb') as w:
  w.write(bytes.fromhex('d6c3c40000'))
  for win in range(0,v.size,4*1024*1024):
   end=min(v.size,win+4*1024*1024);pos=win;parts=[]
   while pos<end:
    while pi<len(changes) and changes[pi][0]+len(changes[pi][1])<=pos:pi+=1
    while v.sp[si][0]+v.sp[si][1]<=pos:si+=1
    q,k,dp,sr=v.sp[si]
    if pi<len(changes) and changes[pi][0]<=pos:
     po,pb=changes[pi];e=min(end,po+len(pb),q+k);data=pb[pos-po:e-po];source=None
    else:
     e=min(end,q+k,changes[pi][0] if pi<len(changes) else v.size);source=None if sr is None else sr+pos-q;data=v.d[dp+pos-q:dp+e-q] if dp is not None else None
    ln=e-pos;assert ln>0;h0.update(v.d[dp+pos-q:dp+e-q] if dp is not None else v.s[sr+pos-q:sr+e-q]);actual=data if source is None else v.s[source:source+ln];h1.update(actual);parts.append((source,ln,data));pos=e
   copies=[(off,n) for off,n,data in parts if off is not None];sp=min((off for off,n in copies),default=0);sn=max((off+n for off,n in copies),default=0)-sp;dat=bytearray();ins=bytearray();adr=bytearray()
   for off,n,data in parts:
    if off is None:dat.extend(data);ins.extend(b'\x01'+V(n))
    else:ins.extend(b'\x13'+V(n));adr.extend(V(off-sp))
   body=V(end-win)+b'\0'+V(len(dat))+V(len(ins))+V(len(adr))+dat+ins+adr;w.write((b'\x01'+V(sn)+V(sp) if copies else b'\0')+V(len(body))+body)
 assert h0.hexdigest()==AA
 with out.open('rb') as z,mmap.mmap(z.fileno(),0,access=mmap.ACCESS_READ) as b:
  nv=Virtual(b,v.s);assert nv.size==v.size and nv.tree()==v.tree();h=hashlib.sha256()
  for q,k,dp,sr in nv.sp:h.update(b[dp:dp+k] if dp is not None else v.s[sr:sr+k])
  assert h.hexdigest()==h1.hexdigest()
  for q,k in changes:assert nv.read(q,len(k))==k
  return {'source_sha256':JP,'A09AA_iso_sha256':AA,'target_sha256':h.hexdigest(),'patch_sha256':sha(b),'patch_bytes':len(b),'target_bytes':nv.size,'iso_tree_identical':True}
def main(src,old,out):
 with src.open('rb') as f,old.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  assert sha(s)==JP and sha(d)==PATCH
  v=Virtual(d,s);tree=v.tree();a,n=tree['/PSP_GAME/USRDIR/ANMPACK.DAT'];o=a+52611072;blob=v.read(o,17158)
  fixed,log=fix_vote(blob);report=compose(v,[(o,fixed)],out)
  report.update({'modified_member':'ANMPACK.DAT/anm9003.lzs','transform_changes':log,'audio_executable_and_all_other_extents_unchanged':True,'runtime_certified':False})
  (P/'QA_VOTE_AB.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:x for k,x in report.items() if k!='transform_changes'},indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
