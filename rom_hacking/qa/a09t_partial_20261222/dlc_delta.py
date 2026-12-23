from build_delta import *
def binary_ops(src,dst):
 # Exact source matches; generic VCDIFF differential on user-supplied payloads.
 B=32;index={src[i:i+B]:i for i in range(0,len(src)-B+1,B)};pos=pending=0
 while pos+B<=len(dst):
  j=index.get(dst[pos:pos+B])
  if j is None:pos+=1;continue
  if pos>pending:yield(pending,pos-pending,None)
  n=B
  while pos+n+512<=len(dst) and j+n+512<=len(src) and src[j+n:j+n+512]==dst[pos+n:pos+n+512]:n+=512
  while pos+n<len(dst) and j+n<len(src) and src[j+n]==dst[pos+n]:n+=1
  yield(pos,n,j);pos+=n;pending=pos
 if pending<len(dst):yield(pending,len(dst)-pending,None)

def encode_delta(src,dst):
 # One window, source offset zero, safe COPY addresses only.
 dat=bytearray();inst=bytearray();adr=bytearray();p=0
 for at,n,s in binary_ops(src,dst):
  assert at==p and n>0;p+=n
  if s is None:dat.extend(dst[at:at+n]);inst.extend(b'\x01'+V(n))
  else:assert src[s:s+n]==dst[at:at+n];inst.extend(b'\x13'+V(n));adr.extend(V(s))
 assert p==len(dst);body=V(len(dst))+b'\0'+V(len(dat))+V(len(inst))+V(len(adr))+dat+inst+adr
 output=bytes.fromhex('d6c3c40000')+b'\x01'+V(len(src))+b'\0'+V(len(body))+body
 # Reconstruct target in memory solely to independently verify the differential.
 h=hashlib.sha256();pos=0
 for at,n,raw,s in spans(output):
  assert at==pos;v=output[raw:raw+n] if s is None else src[s:s+n];assert v==dst[at:at+n];h.update(v);pos+=n
 assert pos==len(dst) and h.hexdigest()==sha(dst)
 return output


