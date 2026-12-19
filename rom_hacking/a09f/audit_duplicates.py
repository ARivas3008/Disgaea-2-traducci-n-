"""Find independently stored raw ANM texture copies with exactly matching original pixels, UV, palette and geometry."""
import sys,mmap,struct,hashlib,json
from pathlib import Path
from native_b import dec,start,nis,atlas
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def anm_members(m):
 for o,di,key in [(511639552,52920,'START'),(518193152,53108,'VM'),(517734400,53044,'VM2'),(516653056,52980,'VM2.dat')]:
  l=struct.unpack_from('<I',m,di)[0];s=m[o:o+l];s=s if key.endswith('.dat') else dec(s)
  for n,b in start(s):
   if n.startswith('anm'):yield key+'/'+n,b
 for base,dir,pack in [(579371008,51306,'ANM'),(647725056,53126,'SHORT')]:
  # Original CH links independent pack size; SHORT entry use fixed inventory instead.
  l=68324111 if pack=='ANM' else 6988559
  for n,b in nis(m[base:base+l]):
   if n.startswith('anm'):yield pack+'/'+n,dec(b) if n.endswith('.lzs') else b
def planes(s):
 pos=16;bi=0
 while pos+56<=len(s):
  n=struct.unpack_from('<I',s,pos)[0]
  if n<56 or pos+n>len(s):break
  b=s[pos+4:pos+n];offs=struct.unpack_from('<9I',b,20)
  try:tex=list(struct.iter_unpack('<IHHBBBB',b[offs[4]-4:offs[5]-4]))
  except:break
  for ti,t in enumerate(tex):
   _,w,h,nb,*_=t
   if w<64 or h<32 or nb not in (4,8):continue
   try:
    a=atlas(s,bi,ti);pp=a['paloffs'][0];pal=s[pp:pp+4*(1<<nb)]
    yield bi,ti,(w,h,nb,H(a['raw']),H(pal),tuple(a['uv'])),H(a['raw'])
   except:pass
  pos+=n;bi+=1
def main():
 with open(sys.argv[1],'rb') as f,open(sys.argv[2],'rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as jp,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as cur:
  rt={};hashes={};coverage=0
  for (na,a),(nb,b) in zip(anm_members(jp),anm_members(cur)):
   assert na==nb,(na,nb);aa=list(planes(a));bb=list(planes(b))
   if len(aa)!=len(bb):print('different geometry',na,flush=True);continue
   for (bi,ti,orig,h),(bj,tj,now,k) in zip(aa,bb):
    if (bi,ti)!=(bj,tj):continue
    label=f'{na}/{bi}/{ti}';coverage+=1
    rt.setdefault(orig,[]).append((label,h,k))
  hits=[]
  for key,items in rt.items():
   changed=[i for i in items if i[1]!=i[2]];un=[i for i in items if i[1]==i[2]]
   if changed and un and len(set(i[2] for i in changed))==1:
    hits.append(dict(dim=key[:3],translated=[i[0] for i in changed],unchanged=[i[0] for i in un]))
  rep=dict(planes=coverage,groups=len(rt),candidates=hits)
  (P/'duplicate_audit.json').write_text(json.dumps(rep,indent=2));print(json.dumps(rep,indent=2))
if __name__=='__main__':main()
