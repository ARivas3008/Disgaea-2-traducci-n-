import hashlib
JP_SHA="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"

def sha(x):return hashlib.sha256(x).hexdigest()

def varint(b,p):
 n=0
 while True:
  x=b[p];p+=1;n=(n<<7)|(x&127)
  if not x&128:return n,p

def windows(d):
 assert d[:5]==bytes.fromhex("d6c3c40000")
 p=5;t=0
 while p<len(d):
  kind=d[p];p+=1;assert kind in (0,1)
  if kind:source_len,p=varint(d,p);source_start,p=varint(d,p)
  else:source_len=source_start=0
  size,p=varint(d,p);end=p+size;target_len,p=varint(d,p);assert d[p]==0;p+=1
  data_len,p=varint(d,p);inst_len,p=varint(d,p);addr_len,p=varint(d,p)
  data_pos=p;ins=p+data_len;ip=ins;addr=ins+inst_len;ap=addr;start=t
  assert addr+addr_len==end
  spans=[]
  while ip<addr:
   op=d[ip];ip+=1;assert op in (1,19)
   length,ip=varint(d,ip)
   if op==1:spans.append((t,length,data_pos,None));data_pos+=length
   else:
    off,ap=varint(d,ap);assert kind and off+length<=source_len
    spans.append((t,length,None,source_start+off))
   t+=length
  assert data_pos==ins and ip==addr and ap==end and t-start==target_len
  yield spans;p=end
 assert p==len(d)



