"""Small, ordinary VCDIFF backup: transforms the old patch file into the new patch file.
Not a direct game patch. No game ISO required for this transformation."""
import sys, struct, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'a09q_work'))
from vcdiff import V,spans
A=Path(sys.argv[1]).read_bytes();B=Path(sys.argv[2]).read_bytes();O=Path(sys.argv[3])
assert hashlib.sha256(A).hexdigest()=='2f30069290082aefb0afb56511f3aa6e7e82fa35995a8ae4edc88566449a4221'
assert hashlib.sha256(B).hexdigest()=='3b6d3e32ff3a9430fd53c98e521257410cda9c87028f3ef6b99c4ffc6c02ee70'
from collections import defaultdict
index=defaultdict(list)
for p in range(0,len(A)-16+1,128):index[A[p:p+16]].append(p)
def match(i,end):
 if i+16>end:return None,0
 candidates=index.get(B[i:i+16])
 if not candidates:return None,0
 bestp=None;bestn=0
 for p in sorted(candidates,key=lambda p:abs(p-i))[:6]:
  l=16;z=min(end-i,len(A)-p)
  while l+4096<=z and A[p+l:p+l+4096]==B[i+l:i+l+4096]:l+=4096
  while l<z and A[p+l]==B[i+l]:l+=1
  if l>bestn:bestp,bestn=p,l
  if bestn==end-i:break
 return bestp,bestn
with O.open('wb') as fout:
 fout.write(bytes.fromhex('d6c3c40000'))
 for base in range(0,len(B),4<<20):
  end=min(base+(4<<20),len(B));pos=base;parts=[];litbase=base
  while pos<end:
   src,n=match(pos,end)
   if n>=32:
    if litbase<pos:parts.append((None,pos-litbase,B[litbase:pos]))
    parts.append((src,n,None));pos+=n;litbase=pos
   else:pos+=1
  if litbase<end:parts.append((None,end-litbase,B[litbase:end]))
  copies=[(s,n) for s,n,b in parts if s is not None];sp=min((s for s,n in copies),default=0);sn=max((s+n for s,n in copies),default=0)-sp
  dat=bytearray();ins=bytearray();adr=bytearray()
  for s,n,b in parts:
   if s is None:dat.extend(b);ins.extend(b'\x01'+V(n))
   else:ins.extend(b'\x13'+V(n));adr.extend(V(s-sp))
  body=V(end-base)+b'\0'+V(len(dat))+V(len(ins))+V(len(adr))+dat+ins+adr
  fout.write((b'\x01'+V(sn)+V(sp) if copies else b'\0')+V(len(body))+body)
d=O.read_bytes();h=hashlib.sha256()
for q,n,p,s in spans(d):
 raw=d[p:p+n] if p is not None else A[s:s+n]
 assert raw==B[q:q+n];h.update(raw)
assert h.hexdigest()==hashlib.sha256(B).hexdigest()
print(O,len(d),hashlib.sha256(d).hexdigest())
