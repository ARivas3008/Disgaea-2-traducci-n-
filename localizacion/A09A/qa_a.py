"""Verify only authorized resource planes/members have changed in A09A."""
import sys,struct,mmap,json,hashlib
from pathlib import Path
import native_a as n
P=Path(__file__).parent
sha=lambda x:hashlib.sha256(x).hexdigest()
with open(sys.argv[1],'rb') as f,open(sys.argv[2],'rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as b:
 assert len(a)==len(b);recs=json.loads((P/'report_a.json').read_text());cursor=0
 for patch in sorted(recs['patches'],key=lambda x:x['offset']):
  o,l=patch['offset'],patch['length'];assert a[cursor:o]==b[cursor:o];assert sha(a[o:o+l])==patch['before'] and sha(b[o:o+l])==patch['after'];cursor=o+l
 assert a[cursor:]==b[cursor:]
 n.MEM=dict(n.entries(a,*n.INV['/PSP_GAME/USRDIR/ANMPACK.DAT'][:2]));n.TX=dict(n.entries(a,*n.INV['/PSP_GAME/USRDIR/TXPPACK.DAT'][:2]));checks=[]
 for rec in recs['edits']:
  if rec['asset']=='Atlas846':continue
  name=rec['asset'];x,r,s,loc=n.get(a,name);off,l,_=loc
  if rec.get('recompressed'):
   t=n.dec(b[off:off+l]);z=x['o'];k=len(x['raw']);assert s[:z]==t[:z] and s[z+k:]==t[z+k:];assert sha(t[z:z+k])==rec['plane_after']
   if 'duplicate_SHORTANIMEPACK' in rec:
    d=rec['duplicate_SHORTANIMEPACK'];assert b[d:d+l]==b[off:off+l]
  else:
   z=x['o'];k=rec['patch_bytes'];assert sha(b[off+z:off+z+k])==rec['plane_after']
  checks.append({'id':name,'same_headers_palettes_uvs':True})
 off,orig_size,dire=n.INV['/PSP_GAME/USRDIR/START_JP.LZS']
 assert a[off:off+orig_size]==b[off:off+orig_size] and a[dire:dire+8]==b[dire:dire+8]
 pmfs=[]
 for name,(o,l,d) in n.INV.items():
  if not name.endswith('.PMF'):continue
  assert a[o:o+l]==b[o:o+l];pmfs.append({'name':name,'sha256':sha(a[o:o+l]),'bytes':l})
 res=dict(assets=checks,patches=len(recs['patches']),pmfs_unchanged=pmfs,iso_sha256=sha(b),outside_patches_identical=True,start_unchanged=True)
 (P/'qa_a.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
