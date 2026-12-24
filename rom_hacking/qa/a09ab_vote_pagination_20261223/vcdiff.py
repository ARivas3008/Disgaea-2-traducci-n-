"""Read and encode the subset of VCDIFF used by A08X/Y."""
def var(d,i):
 x=0
 while True:
  v=d[i];i+=1;x=(x<<7)|(v&127)
  if v<128:return x,i
def spans(d):
 assert d[:5]==bytes.fromhex('d6c3c40000')
 i=5;p=0
 while i<len(d):
  flag=d[i];i+=1;assert flag in (0,1),flag
  if flag:sn,i=var(d,i);sp,i=var(d,i)
  else:sn=sp=0
  dn,i=var(d,i);end=i+dn
  tn,i=var(d,i);assert d[i]==0;i+=1
  a,i=var(d,i);b,i=var(d,i);c,i=var(d,i)
  dp=i;ip=i+a;ap=ip+b;ie=ap;assert ap+c==end
  q=p
  while ip<ie:
   op=d[ip];ip+=1
   if op==1 or 2<=op<=18:
    if op==1:n,ip=var(d,ip)
    else:n=op-1
    yield q,n,dp,None;dp+=n
   elif op==19 or 20<=op<=34:
    if op==19:n,ip=var(d,ip)
    else:n=op-16
    adr,ap2=var(d,ap);ap=ap2
    assert adr+n<=sn
    yield q,n,None,sp+adr
   else:raise ValueError((op,hex(ip),q))
   q+=n
  assert q==p+tn and dp==i+a and ap==end,(q,p,tn,dp,i+a,ap,end)
  p=q;i=end

def V(x):
 r=[x&127];x>>=7
 while x:r.append((x&127)|128);x>>=7
 return bytes(r[::-1])



