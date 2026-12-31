#!/usr/bin/env python3
"""Extract only from authenticated original and cumulative A09AS inputs; do not distribute extracted assets."""
import mmap, subprocess, zipfile
from pathlib import Path
from vcdiff import windows,sha,JP_SHA
from iso9660 import iso_files
from native_b import dec,start,nis
W=Path('.')
d=(W/'A09AS.xdelta').read_bytes()
assert sha(d)=='9b9835fe08bda5206721ae9094c9788656c1c38bc5982f10a99bc87c909bc641'
assert sha((W/'A09AS_DLC.zip').read_bytes())=='def3342d6075779f27ada5ab2c16d14e81de71f2f09a28db0d6755686b5612e5'
with (W/'JP.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as jp:
 assert sha(jp)==JP_SHA
 with (W/'A09AS.iso').open('wb') as out:
  for win in windows(d):
   for t,n,o,s in win:out.write(d[o:o+n] if o is not None else jp[s:s+n])
with (W/'A09AS.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
 assert sha(iso)=='82d327679a029e3526b8364493a38d8ef22fe438a287768666ee51471dad2006'
 files=iso_files(iso)
 def get(name):
  p,n=files[name];return iso[p:p+n]
 (W/'EBOOT.BIN').write_bytes(get('/PSP_GAME/SYSDIR/EBOOT.BIN'))
 assets=dict(start(dec(get('/PSP_GAME/USRDIR/START_JP.LZS'))))
 (W/'fontB.ftd').write_bytes(assets['fontB.ftd'])
 (W/'scripts').mkdir(exist_ok=True)
 for k,b in nis(get('/PSP_GAME/USRDIR/SCRIPTPACK.DAT')):
  if k.startswith('talk'):(W/'scripts'/k).write_bytes(b)
 (W/'scripts/talk00.dat').write_bytes(assets['talk00.dat'])
subprocess.run(['g++','-O3','-std=c++17','lzs_encode_compat.cpp','-o','lzs_encode_compat'],check=True)
