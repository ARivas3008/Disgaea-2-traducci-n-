#!/usr/bin/env python3
"""Cumulative DLC updater for verified A09D or A09E inputs (18 files).
No commercial content bundled. Each DLC retains its own START_JP."""
import sys,struct,json,re,hashlib
from pathlib import Path
from audit_regressions import db_records
from lzs_core import dec,start,lzs_replay
from patch_dlc import transform as from_d
P=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def to_f(b):
 assert b.startswith(b'NISPACK\0')
 n=struct.unpack_from('<I',b,12)[0]
 found=[16+44*i for i in range(n) if b[16+44*i:48+44*i].split(b'\0')[0]==b'start_jp.lzs'];assert len(found)==1
 t=found[0];o,z=struct.unpack_from('<II',b,t+32);assert o+z==len(b)
 packed=b[o:];raw=dec(packed);target=bytearray(raw);p=16+32*struct.unpack_from('<I',raw)[0];ct=0
 for name,m in start(raw):
  if name=='InProgramTxtDB.dat':
   q=8;v=bytearray(m)
   for row in db_records(m):
    new,k=re.subn(rb'(?<![A-Za-z0-9_])LV(?![A-Za-z0-9_])',b'NV',row);ct+=k;v[q:q+len(row)]=new;q+=len(row)+2
   target[p:p+len(m)]=v
  p+=len(m)
 assert ct==7 and p==len(raw)
 new=lzs_replay(packed,bytes(target));assert dec(new)==target
 assert [k for (k,m),(l,v) in zip(start(raw),start(dec(new))) if m!=v]==['InProgramTxtDB.dat']
 out=bytearray(b[:o]);struct.pack_into('<I',out,t+36,len(new));out.extend(new)
 return bytes(out)
def main():
 src,dest=map(Path,sys.argv[1:3])
 d=json.loads((P/'dlc_input_manifest.json').read_text());e=json.loads((P/'dlc_a09e_manifest.json').read_text());f=json.loads((P/'dlc_a09f_manifest.json').read_text())
 # Check every source hash before writing any output.
 for k in d:assert sha((src/k).read_bytes()) in (d[k],e[k]),f'Unsupported file: {k}'
 dest.mkdir(exist_ok=False);cache={}
 for k in d:
  b=(src/k).read_bytes();h=sha(b)
  if h not in cache:
   if h==d[k]:b,_=from_d(b);assert sha(b)==e[k]
   cache[h]=to_f(b)
  new=cache[h];assert sha(new)==f[k];(dest/k).write_bytes(new)
 if (src/'PARAM.PBP').is_file():(dest/'PARAM.PBP').write_bytes((src/'PARAM.PBP').read_bytes())
 print('18 DLC A09F verified')
if __name__=='__main__':main()
