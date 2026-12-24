"""Small VCDIFF between cumulative patch files (not ISO images)."""
import sys,hashlib,struct
from pathlib import Path
from vcdiff import V,spans
def common(a,b,pa,pb,maxn):
 lo,hi=0,maxn
 while lo<hi:
  n=(lo+hi+1)//2
  if a[pa:pa+n]==b[pb:pb+n]:lo=n
  else:hi=n-1
 return lo
def build(a,b):
 prefix=common(a,b,0,0,min(len(a),len(b)))
 suffix=common(a[::-1],b[::-1],0,0,min(len(a),len(b))-prefix)
 end=len(b)-suffix;sa=len(a)-suffix
 ix={}
 for p in range(prefix,sa-31,128):
  ix.setdefault(a[p:p+32],p)
 ops=[(0,prefix,None)] if prefix else []
 i=prefix;start=i
 while i+32<=end:
  p=ix.get(b[i:i+32])
  if p is None:i+=1;continue
  if i>start:ops.append((None,i-start,b[start:i]))
  n=common(a,b,p,i,min(sa-p,end-i))
  ops.append((p,n,None));i+=n;start=i
 if start<end:ops.append((None,end-start,b[start:end]))
 if suffix:ops.append((sa,suffix,None))
 assert sum(n for p,n,d in ops)==len(b)
 out=bytearray(bytes.fromhex('d6c3c40000'));done=0;k=0;within=0
 while done<len(b):
  target=min(len(b)-done,4*1024*1024);parts=[];rem=target
  while rem:
   p,n,d=ops[k];ln=min(rem,n-within)
   parts.append((None if p is None else p+within,ln,d[within:within+ln] if p is None else None))
   rem-=ln;within+=ln
   if within==n:k+=1;within=0
  copies=[(p,n) for p,n,d in parts if p is not None]
  sp=min((p for p,n in copies),default=0);sn=max((p+n for p,n in copies),default=0)-sp
  dat=bytearray();ins=bytearray();adr=bytearray()
  for p,n,d in parts:
   if p is None:dat+=d;ins+=b'\x01'+V(n)
   else:ins+=b'\x13'+V(n);adr+=V(p-sp)
  body=V(target)+b'\0'+V(len(dat))+V(len(ins))+V(len(adr))+dat+ins+adr
  out+=(b'\x01'+V(sn)+V(sp) if copies else b'\0')+V(len(body))+body
  done+=target
 res=b''.join(out[dp:dp+n] if sp is None else a[sp:sp+n] for q,n,dp,sp in spans(out))
 assert res==b
 return out
if __name__=='__main__':
 ap,bp,op=map(Path,sys.argv[1:]);a=ap.read_bytes();b=bp.read_bytes();o=build(a,b);op.write_bytes(o);print('Verified',len(o),hashlib.sha256(o).hexdigest())

