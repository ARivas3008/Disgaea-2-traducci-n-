"""Create deterministic, uncompressed RAR 4 archive and verify with libarchive."""
from pathlib import Path
import struct,zlib,sys,ctypes,ctypes.util,hashlib
def header(t,flags,body=b''):
 h=struct.pack('<BHH',t,flags,7+len(body))+body
 return struct.pack('<H',zlib.crc32(h)&0xffff)+h
def create(root,output):
 with output.open('wb') as o:
  o.write(b'Rar!\x1a\x07\x00')
  o.write(header(0x73,0,struct.pack('<HI',0,0)))
  for f in sorted(root.rglob('*')):
   if not f.is_file():continue
   name=str(f.relative_to(root)).replace('/','\\').encode('ascii');b=f.read_bytes();dos=(46<<25)|(12<<21)|(18<<16)
   body=struct.pack('<IIBIIBBHI',len(b),len(b),3,zlib.crc32(b),dos,20,0x30,len(name),0o100644)+name
   o.write(header(0x74,0x8000,body));o.write(b)
  o.write(header(0x7b,0))
def verify(root,filename):
 lib=ctypes.CDLL(ctypes.util.find_library('archive'));ptr=ctypes.c_void_p
 def func(n,r,args):f=getattr(lib,n);f.restype=r;f.argtypes=args;return f
 new=func('archive_read_new',ptr,[]);a=new()
 setup=func('archive_read_support_format_rar',ctypes.c_int,[ptr]);assert setup(a)==0
 op=func('archive_read_open_filename',ctypes.c_int,[ptr,ctypes.c_char_p,ctypes.c_size_t]);assert op(a,str(filename).encode(),65536)==0
 nex=func('archive_read_next_header',ctypes.c_int,[ptr,ctypes.POINTER(ptr)]);namefn=func('archive_entry_pathname',ctypes.c_char_p,[ptr]);read=func('archive_read_data',ctypes.c_ssize_t,[ptr,ptr,ctypes.c_size_t]);free=func('archive_read_free',ctypes.c_int,[ptr])
 seen=set();buf=ctypes.create_string_buffer(65536);e=ptr()
 while True:
  rc=nex(a,ctypes.byref(e))
  if rc==1:break
  assert rc==0,rc
  name=namefn(e).decode().replace('\\','/');f=root/name;assert f.is_file() and name not in seen;seen.add(name);h=hashlib.sha256()
  while (n:=read(a,buf,len(buf)))>0:h.update(buf.raw[:n])
  assert n==0 and h.digest()==hashlib.sha256(f.read_bytes()).digest(),name
  print('verified',name)
 assert seen=={str(f.relative_to(root)) for f in root.rglob('*') if f.is_file()};assert free(a)==0
if __name__=='__main__':
 root=Path(sys.argv[1]);out=Path(sys.argv[2]);create(root,out);verify(root,out)
