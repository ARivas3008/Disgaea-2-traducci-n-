#!/usr/bin/env python3
"""Recover exact A09AL and A09AG input fixtures from user-provided archives."""
from pathlib import Path
import mmap,json,zipfile
from build_a09ak import windows,sha,JP_SHA
from audit_charhelp import iso_files,get,decode_lzs
from native_b import start
R=Path(__file__).resolve().parent

def apply(patch,source,dest):
 with dest.open('wb') as f:
  for win in windows(patch):
   for t,n,o,s in win:f.write(patch[o:o+n] if o is not None else source[s:s+n])

def main():
 d=(R/'A09AL.xdelta').read_bytes();assert sha(d)=='7320ee0d859652b1699463e1250f7de01445d8956fe6debe729d99e121261d54'
 with (R/'JP.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as src:
  assert sha(src)==JP_SHA;apply(d,src,R/'A09AL.iso')
 with (R/'A09AL.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
  assert sha(iso)=='9b50dfcc9ee151c3f014b72ed068138b1604fa2087f9cdbc22180dcfef76f6b1'
  p=R/'extracted/A09AL';p.mkdir(parents=True,exist_ok=True);fs=iso_files(iso);(p/'EBOOT.BIN').write_bytes(get(iso,fs,'/PSP_GAME/SYSDIR/EBOOT.BIN'))
  s=get(iso,fs,'/PSP_GAME/USRDIR/START_JP.LZS');(p/'START_JP.LZS').write_bytes(s);(p/'START_JP').mkdir(exist_ok=True)
  for n,b in start(decode_lzs(s)):(p/'START_JP'/n).write_bytes(b)
 for n in ('dlc_delta','dlc_ac','dlc_ag'):(R/n).mkdir(exist_ok=True)
 with zipfile.ZipFile(R/'Disgaea2_A09AC_DLC_ES_18_EDAT.zip') as ac,zipfile.ZipFile(R/'Disgaea2_A09AG_DLC_ES_ACUMULATIVOS_DESDE_A09AC.zip') as ag:
  def read(z,n):return z.read(next(p for p in z.namelist() if p.rsplit('/',1)[-1]==n))
  manifest=read(ag,'MANIFIESTO.json');(R/'dlc_delta/MANIFIESTO.json').write_bytes(manifest)
  for x in json.loads(manifest)['entries']:
   src=read(ac,x['file']);d=read(ag,x['patch']);assert sha(src)==x['source_sha256'] and sha(d)==x['patch_sha256'];p=R/'dlc_ag'/x['file'];apply(d,src,p);assert sha(p.read_bytes())==x['target_sha256']
if __name__=='__main__':main()
