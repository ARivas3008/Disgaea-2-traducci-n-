#!/usr/bin/env python3
"""Generate a local binary delta, not a game image. Format D2DP1.
Source and target hashes must be supplied from independently verified manifests.
For a partial-source fixture, the missing region MUST be copied at identical
offsets. The actual Windows patcher always validates full source and target SHA256.
"""
import gzip, hashlib, json, mmap, pathlib, struct, sys
P=pathlib.Path
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
class Writer:
 def __init__(self,out):
  self.out=out;self.f=gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0,compresslevel=9);self.f.write(b'D2DP1\0');self.pending=None;self.count=0;self.lit=0;self.copied=0
 def flush(self):
  if not self.pending:return
  a=self.pending
  if a[0]==1:self.f.write(struct.pack('<BQI',1,a[1],a[2]));self.copied+=a[2]
  else:self.f.write(struct.pack('<BI',2,len(a[1])));self.f.write(a[1]);self.lit+=len(a[1])
  self.count+=1;self.pending=None
 def copy(self,offset,n):
  if not n:return
  if self.pending and self.pending[0]==1 and self.pending[1]+self.pending[2]==offset and self.pending[2]+n<2**32:
   self.pending=(1,self.pending[1],self.pending[2]+n)
  else:self.flush();self.pending=(1,offset,n)
 def literal(self,b):
  if not b:return
  if self.pending and self.pending[0]==2 and len(self.pending[1])+len(b)<=4<<20:self.pending[1].extend(b)
  else:self.flush();self.pending=(2,bytearray(b))
 def finish(self):
  self.flush();self.f.write(b'\0');self.f.close();self.out.flush()
def offset_delta(src,dst,output,known_prefix=None):
 with src.open('rb') as sf,dst.open('rb') as tf,output.open('xb') as f:
  with mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as t:
   if known_prefix is not None:
    if len(t)<len(s):raise ValueError('unexpected truncation')
    for i in range(known_prefix,len(s),4<<20):
     j=min(i+(4<<20),len(s))
     if s[i:j]!=t[i:j]:raise ValueError('unknown source tail changed')
   w=Writer(f)
   # Keep the entire unknown suffix as a source copy. No fixture zero padding
   # may become a literal in the shipped delta.
   end=min(len(s),len(t)) if known_prefix is None else known_prefix
   for i in range(0,end,4096):
    j=min(end,i+4096);a=s[i:j];b=t[i:j]
    if a==b:w.copy(i,j-i)
    else:
     # Preserve identical prefix and suffix of each changed block.
     lo=0;hi=len(b)
     while lo<hi and a[lo]==b[lo]:lo+=1
     while hi>lo and a[hi-1]==b[hi-1]:hi-=1
     w.copy(i,lo);w.literal(b[lo:hi]);w.copy(i+hi,len(b)-hi)
   if known_prefix is not None:w.copy(known_prefix,len(s)-known_prefix)
   if len(t)>len(s):w.literal(t[len(s):])
   w.finish();return dict(ops=w.count,literal_bytes=w.lit,copy_bytes=w.copied,delta_bytes=output.stat().st_size)
def matching_delta(src,dst,output):
 s=src.read_bytes();t=dst.read_bytes()
 # Exact 32-byte anchors sampled every 16 bytes; all copy runs verified by bytes.
 n=32;index={}
 for i in range(0,len(s)-n+1,16):index.setdefault(s[i:i+n],i)
 with output.open('xb') as f:
  w=Writer(f);p=0;start=0
  while p<=len(t)-n:
   off=index.get(t[p:p+n])
   if off is None:p+=1;continue
   size=n;lim=min(len(s)-off,len(t)-p)
   while size+4096<=lim and s[off+size:off+size+4096]==t[p+size:p+size+4096]:size+=4096
   while size+32<=lim and s[off+size:off+size+32]==t[p+size:p+size+32]:size+=32
   while size<lim and s[off+size]==t[p+size]:size+=1
   # Recover matching bytes immediately preceding the anchor.
   while p>start and off>0 and s[off-1]==t[p-1]:p-=1;off-=1;size+=1
   w.literal(t[start:p]);w.copy(off,size);p+=size;start=p
  w.literal(t[start:]);w.finish()
  return dict(ops=w.count,literal_bytes=w.lit,copy_bytes=w.copied,delta_bytes=output.stat().st_size)
def metadata(src,dst,delta,source_sha=None,target_sha=None):
 return dict(source_sha256=source_sha or sha(src),target_sha256=target_sha or sha(dst),source_bytes=src.stat().st_size,target_bytes=dst.stat().st_size,delta=delta.name)
