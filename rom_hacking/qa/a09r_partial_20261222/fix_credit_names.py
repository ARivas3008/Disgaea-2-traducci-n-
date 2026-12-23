"""Restore two proved corrections to user-created translated credit labels, from A09Q."""
import sys,struct,hashlib,mmap,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'a09q_work'))
import build_delta as base
from probe import Virtual
from native_b import unsw,sw
sha=lambda b:hashlib.sha256(b).hexdigest()

def pack_members(b):
 n=struct.unpack_from('<I',b,12)[0]
 for i in range(n):
  p=16+44*i;k=b[p:p+32].split(b'\0')[0].decode();o,z=struct.unpack_from('<II',b,p+32);yield k,o,z

def blocks(b):
 n=struct.unpack_from('<I',b)[0];p=16
 assert n<=200
 for i in range(n):
  assert p+60<=len(b);z=struct.unpack_from('<I',b,p)[0];assert z>=60 and p+z<=len(b)
  s=b[p+4:p+z];h=struct.unpack_from('<10H',s);off=struct.unpack_from('<9I',s,20)
  if all(4<=v<=z for v in off) and list(off)==sorted(off):
   try:yield i,p,z,h,list(struct.iter_unpack('<IHHBBBB',s[off[4]-4:off[5]-4])),list(struct.iter_unpack('<II',s[off[3]-4:off[4]-4])),list(struct.iter_unpack('<8H',s[off[5]-4:off[6]-4]))
   except struct.error:pass
  p+=z

def main():
 root=HERE.parent;delta=next((root/'deliverables').glob('*A09Q*JP_ES.xdelta'));source=root/'a09q_work'/'source.iso';dest=root/'deliverables'/'Disgaea2_A09R_PARCIAL_ACUMULATIVO_JP_ES.xdelta';base.BASE_SHA='ecb79e507bb1b629ee61a4c39bfac5a517891b9a86dc4e16244cd665975d1d7f'
 with delta.open('rb') as df,source.open('rb') as sf,mmap.mmap(df.fileno(),0,access=mmap.ACCESS_READ) as d,mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as s:
  assert sha(d)=='e195a8f145c962280b78d94e6f4ccb7fc875167545d00b60ac4ddf9723276982' and sha(s)==base.JP_SHA
  v=Virtual(d,s);t=v.tree();o,n=t['/PSP_GAME/USRDIR/ANMPACK.DAT'];pack=v.read(o,n);changes=[];rep=[]
  for name,a,z in pack_members(pack):
   if name not in ('anm8312.dat','anm8608.dat'):continue
   b=pack[a:a+z];bi,p,n,h,ts,pals,uv=next(x for x in blocks(b) if x[0]==1 and x[3][0]==6902);tex,w,hh,nb,_,_,flag=ts[3]
   assert (w,hh,nb,flag)==(256,256,4,1) and (3,0,0,0,136,0,64,20) in uv
   offset=o+a+p+tex;old=v.read(offset,32768);q=unsw(old,w,hh,nb);pal=np.frombuffer(b[p+pals[0][0]:p+pals[0][0]+64],np.uint8).reshape(16,4);blank=int(q[0,199]);assert pal[blank,3]==0 and not np.any(pal[q[:20,198:200],3]);assert np.count_nonzero(pal[q[:20,191:198],3])>25
   dst=q.copy();dst[:20,191:198]=blank;mask=np.ones(q.shape,bool);mask[:20,191:198]=False;assert np.array_equal(dst[mask],q[mask]);new=sw(dst,4);assert len(new)==len(old) and np.array_equal(unsw(new,w,hh,nb),dst)
   changes.append((offset,new));rep.append({'member':name,'block':1,'texture':3,'target_offset':offset,'roi':[191,0,7,20],'old':'Directora','new':'Director','before_sha256':sha(old),'after_sha256':sha(new),'outside_roi_same':True})
  assert len(changes)==2
  qa=base.compose_target(v,changes,dest);qa.update({'credit_name_corrections':rep,'audio_runtime_certified':False,'font_runtime_certified':False,'hud_runtime_certified':False,'pagination_runtime_certified':False,'japanese_graphics_runtime_certified':False,'scope':'partial; restores native credit corrections only, preserves A09Q'});
  with dest.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as qd:
   w=Virtual(qd,s);cur=0
   for a,b in sorted(changes)+[(v.size,b'')]:
    for j in range(cur,a,4*1024*1024):
     k=min(a-j,4*1024*1024);assert v.read(j,k)==w.read(j,k),hex(j)
    cur=a+len(b)
  qa['outside_declared_ranges_equal']=True;(HERE/'QA_ISO_NAMES.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n');print('PASS',qa['patch_sha256'],qa['target_sha256'],flush=True)
if __name__=='__main__':main()
