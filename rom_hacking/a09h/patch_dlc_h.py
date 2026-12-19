#!/usr/bin/env python3
"""Update existing A09G DLC to native non-overlap LZS, preserving every decoded member."""
import sys,struct,json,hashlib,zipfile,re
from pathlib import Path
from strict_lzs import repair,decode_lzs
def sha(b):return hashlib.sha256(b).hexdigest()
def transform(b):
 assert b.startswith(b'NISPACK\0')
 n=struct.unpack_from('<I',b,12)[0]
 found=[16+44*i for i in range(n) if b[16+44*i:48+44*i].split(b'\0')[0]==b'start_jp.lzs'];assert len(found)==1
 t=found[0];o,z=struct.unpack_from('<II',b,t+32);assert o+z==len(b)
 new,ct=repair(b[o:]); assert decode_lzs(b[o:])[0]==decode_lzs(new,strict=True)[0]
 out=bytearray(b[:o]);struct.pack_into('<I',out,t+36,len(new));out.extend(new)
 return bytes(out),ct
def main():
 src,dest=map(Path,sys.argv[1:3]);cache={};files={};stats={}
 with zipfile.ZipFile(src) as zin,zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,6) as zout:
  expected=json.loads(zin.read('VERIFICACION_SHA256.json'))['files'];assert len(expected)==18
  for k,h in expected.items():
   assert re.fullmatch(r'DL_JP_\d\d\.EDAT',k)
   b=zin.read(k);assert sha(b)==h
   if h not in cache:
    cache[h]=transform(b)
    v,c=cache[h];stats[h]={'fixed':c,'new_sha256':sha(v),'before':len(b),'after':len(v)}
   v,c=cache[h];zout.writestr(k,v);files[k]=sha(v)
  assert len(cache)==5
  zout.writestr('VERIFICACION_SHA256.json',json.dumps({'release':'A09H','base':'A09G','files':files,'variants':stats},indent=2))
  zout.writestr('LEEME.txt',('DLC A09H: sustituye únicamente los 18 EDAT de tu instalación A09G. Conserva PARAM.PBP y demás archivos. Cada START_JP se conserva íntegramente al descomprimir; se corrigen referencias LZS no compatibles con la rutina original. Verificación estructural de las 5 variantes y 18 hashes. Prueba individual de eventos DLC pendiente.\n').encode())
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None and all(sha(z.read(k))==h for k,h in files.items())
 Path('dlc_report_h.json').write_text(json.dumps({'files':files,'variants':stats},indent=2))
 print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
