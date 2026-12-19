import struct
def dec(s):
 size,packed=struct.unpack_from('<II',s,4);assert packed==len(s)-4
 m=s[12];o=bytearray();i=16
 while i<len(s):
  x=s[i];i+=1
  if x!=m:o.append(x);continue
  dd=s[i];i+=1
  if dd==m:o.append(m);continue
  n=s[i];i+=1
  if dd>m:dd-=1
  assert 0<dd<=len(o) and n>0
  o.extend((o[-dd:]*((n+dd-1)//dd))[:n])
 assert len(o)==size;return bytes(o)
def start(s):
 n=struct.unpack_from('<I',s)[0];h=16+32*n;p=h
 for i in range(n):
  t=16+32*i;end=h+struct.unpack_from('<I',s,t)[0];name=s[t+4:t+32].split(b'\0')[0].decode('ascii');assert p<=end<=len(s);yield name,s[p:end];p=end
 assert p==len(s)
def lzs_replay(s,target):
 # Replay identical original tokens; when not applicable, encode just that token's span
 # as literals or local matching backrefs. Preserve format / max distance / marker.
 orig=dec(s);assert len(orig)==len(target)
 m=s[12];out=bytearray(s[:16]);i=16;pos=0
 def lit(x):out.append(x);out.extend(bytes([m]) if x==m else b'')
 def fallback(p,n):
  end=p+n
  while p<end:
   best=0;bd=0
   if end-p>=4:
    needle=target[p:p+3];q=target.rfind(needle,max(0,p-254),p)
    while q>=max(0,p-254) and q!=-1:
     d=p-q;nn=3
     while nn<min(end-p,255) and target[p+nn]==target[p+nn-d]:nn+=1
     if nn>best:best=nn;bd=d
     if nn==min(end-p,255):break
     q=target.rfind(needle,max(0,p-254),q)
   if best>=4:
    out.extend((m,bd+(bd>=m),best));p+=best
   else:lit(target[p]);p+=1
 while i<len(s):
  st=i;x=s[i];i+=1
  if x!=m:n=1;ok=target[pos]==x
  else:
   d=s[i];i+=1
   if d==m:n=1;ok=target[pos]==m
   else:
    n=s[i];i+=1;d-=d>m
    ok=target[pos:pos+n]==(target[pos-d:pos]*((n+d-1)//d))[:n]
  if ok:out.extend(s[st:i])
  else:fallback(pos,n)
  pos+=n
 assert pos==len(target)
 struct.pack_into('<I',out,8,len(out)-4)
 assert dec(out)==target
 return bytes(out)

