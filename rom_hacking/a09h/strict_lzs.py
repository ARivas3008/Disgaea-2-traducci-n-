#!/usr/bin/env python3
"""Native-safe LZS: never emit a copy whose source and destination overlap.
Preserve all valid existing tokens; encode only incompatible backrefs.
"""
import struct

def decode_lzs(s, strict=False):
 size,packed=struct.unpack_from('<II',s,4);assert packed==len(s)-4
 mark=s[12];i=16;o=bytearray();bad=0
 while i<len(s):
  x=s[i];i+=1
  if x!=mark:o.append(x);continue
  d=s[i];i+=1
  if d==mark:o.append(mark);continue
  n=s[i];i+=1;d-=d>mark
  assert 0<d<=len(o) and n>0
  if n>d:
   bad+=1
   assert not strict, (i,d,n)
   o.extend((o[-d:]*((n+d-1)//d))[:n])
  else:o.extend(o[-d:len(o)-d+n])
 assert len(o)==size
 return bytes(o),bad

def repair(s):
 # A non-overlap copy can still reproduce any repeating pattern: copy the
 # initial period, then double from the already-produced output, each time
 # respecting the native 254-byte distance and 255-byte length limits.
 raw,bad=decode_lzs(s);mark=s[12];i=16;out=bytearray(s[:16]);pos=0;fixed=0
 def emit(d,n):
  assert 0<d<=254 and 0<n<=d
  if n<4:
   for x in raw[pos:pos+n]:out.append(x);out.extend(bytes([mark]) if x==mark else b'')
  else:out.extend((mark,d+(d>=mark),n))
 while i<len(s):
  a=i;x=s[i];i+=1;d=0;n=1
  if x==mark:
   d=s[i];i+=1
   if d==mark:d=0
   else:n=s[i];i+=1;d-=d>mark
  if d and n>d:
   # choose largest period multiple <= already available bytes and distance.
   fixed+=1;remaining=n;avail=d
   while remaining:
    distance=min(254//d,avail//d)*d
    count=min(distance,remaining)
    assert raw[pos-distance:pos-distance+count]==raw[pos:pos+count]
    emit(distance,count);pos+=count;remaining-=count;avail+=count
  else:
   out.extend(s[a:i]);pos+=n
 assert pos==len(raw) and fixed==bad
 struct.pack_into('<I',out,8,len(out)-4)
 assert decode_lzs(out,strict=True)==(raw,0)
 return bytes(out),fixed
