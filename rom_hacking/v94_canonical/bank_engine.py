#!/usr/bin/env python3
"""Bank-backed dialogue rows. Diagnostic native MIPS template tested on event 101.
Does not certify every game context or cancellation/concurrency. No game ELF included.
"""
import hashlib,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
MARKER=b'\x7f\x1a'; INLINE=b'\x7f\x1d'
STRIDE_ELF='4d82dd746d985a4d7152e2390065611e7a25e3e1fbfb8cd8a55ceb6bb62426a6'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
class Bank:
 def __init__(self,advance,encode):self.advance=advance;self.encode=encode;self.rows=[];self.ids={}
 def raw(self,s):
  b=self.encode(s);need(len(b)+1<=101 and sum(map(self.advance,s))<=340,'Expanded row exceeds profile')
  raw=b''.join(c.encode('ascii') if 32<=ord(c)<=126 else self.encode(c) for c in s)
  need(b'\0' not in raw and INLINE not in raw and MARKER not in raw,'Marker collision');return b'\x01'+INLINE+raw+b'\0'
 def token(self,s):
  if s not in self.ids:self.ids[s]=len(self.rows);self.rows.append(s)
  i=self.ids[s];need(i<32767,'Bank count exceeds native immediate bound');return b'\x01'+MARKER+bytes([32+(i//95**2)%95,32+(i//95)%95,32+i%95])+b'\0'
 def payload(self,pages):return b'\x02'.join(b''.join(self.token(s) for s in pg) for pg in pages)
 def elf(self,elf):
  need(sha(elf)==STRIDE_ELF,'Wrong RC05 stride112 ELF');n=len(self.rows);need(0<n<32767,'Bank count')
  phoff=struct.unpack_from('<I',elf,28)[0];typ,fo,va,pa,fs,ms,fl,al=struct.unpack_from('<8I',elf,phoff+32)
  need((typ,fo,va,pa,fs,ms,fl,al)==(1,1611136,0x08d3f800,0,72,72,5,16),'Original hook segment')
  prefix=bytearray(bytes.fromhex((HERE/'BANK_TEMPLATE.hex').read_text()));need(len(prefix)==1112 and sha(prefix)=='aca912c49b428a2af85f41abe6a584e34a1aa36060c8c072628b7b5bc210d536','Template hash mismatch')
  need(struct.unpack_from('<I',prefix,548)[0]==0x2d090073,'Native count instruction');struct.pack_into('<I',prefix,548,0x2d090000|n)
  table_addr=va+72+len(prefix);need(table_addr==0x08d3fca0,'Bank table VA')
  bank_data_addr=table_addr+8*n;blob=bytearray();entries=[]
  for s in self.rows:
   raw=self.raw(s);entries.append((bank_data_addr+len(blob)+3,bank_data_addr+len(blob)+len(raw)-1));blob.extend(raw)
  a=bytearray(elf[:fo+fs])+prefix+b''.join(struct.pack('<II',*e) for e in entries)+blob
  newfs=len(a)-fo;newph=(len(a)+15)&~15;a.extend(bytes(newph-len(a)));a.extend(elf[phoff:phoff+32]);a.extend(struct.pack('<8I',1,fo,va,0,newfs,newfs,7,16));struct.pack_into('<I',a,28,newph)
  site=0x08891790-0x08804000+0x54;need(a[site:site+8]==bytes.fromhex('0000b5801800a056'),'Original parser site');a[site:site+8]=bytes.fromhex('14fe340a00000000')
  return bytes(a),{'bank_rows':n,'bank_data_bytes':len(blob),'bank_segment_bytes':newfs,'bank_sha256':sha(blob)}
