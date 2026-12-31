#!/usr/bin/env python3
"""Extract only from authenticated original and cumulative A09AT inputs; do not distribute extracted assets."""
import mmap, subprocess, zipfile
from pathlib import Path
from vcdiff import windows,sha,JP_SHA
from iso9660 import iso_files
from native_b import dec,start,nis
W=Path('.')
d=(W/'A09AT.xdelta').read_bytes()
assert sha(d)=='8328ffc85ba52788fe8d388cf1f2b42f67a6317ccb86549f746b18d2dfc1580c'
assert sha((W/'A09AT_DLC.zip').read_bytes())=='db5b13c51acfe8366f6b939ff49f8b0e5f15f5edc7d590af1ddf84b1a2400c20'
with (W/'JP.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as jp:
 assert sha(jp)==JP_SHA
 with (W/'A09AT.iso').open('wb') as out:
  for win in windows(d):
   for t,n,o,s in win:out.write(d[o:o+n] if o is not None else jp[s:s+n])
with (W/'A09AT.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
 assert sha(iso)=='4d74063db416cadc97a331b832759604054f6c322842a861f12cd4488b0c7bb4'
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

