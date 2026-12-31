from vcdiff import windows

def vint(x):
 r=[x&127];x>>=7
 while x:r.append((x&127)|128);x>>=7
 return bytes(r[::-1])

def encode_window(parts):
 cp=[(s,n) for k,n,s in parts if k=='copy'];lo=min((s for s,n in cp),default=0);hi=max((s+n for s,n in cp),default=0);data=bytearray();ins=bytearray();addr=bytearray();nn=0
 for k,n,s in parts:
  if k=='copy':ins+=b'\x13'+vint(n);addr+=vint(s-lo)
  else:assert len(s)==n;ins+=b'\x01'+vint(n);data+=s
  nn+=n
 body=vint(nn)+b'\0'+vint(len(data))+vint(len(ins))+vint(len(addr))+data+ins+addr
 return (b'\x01'+vint(hi-lo)+vint(lo) if cp else b'\0')+vint(len(body))+body

def compose(d,changes):
 changes=sorted(changes);out=bytearray(d[:5]);
 for win in windows(d):
  ps=[]
  for t,n,o,s in win:
   q=t+n;cur=t
   def old(a,b):
    if b>a:ps.append(('add',b-a,d[o+a-t:o+b-t]) if o is not None else ('copy',b-a,s+a-t))
   for a,b in changes:
    z=a+len(b)
    if a>=q:break
    if z<=cur:continue
    l=max(cur,a);r=min(q,z);old(cur,l);ps.append(('add',r-l,b[l-a:r-a]));cur=r
   old(cur,q)
  out+=encode_window(ps)
 return bytes(out)



