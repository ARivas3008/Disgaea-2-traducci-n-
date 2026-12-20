#!/usr/bin/env python3
"""Read the transparent CLUT entry in the before/after native archive."""
from repair_alignment import *
result={}
for iso in ('A09I.iso','A09J.iso','A09K.iso','../JP.iso'):
 with open(iso,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  pos,n=tree(m)['/PSP_GAME/USRDIR/START_JP.LZS'];r=dec(m[pos:pos+n]);o=offsets(r)
  palettes={}
  for name in ('FontB0000.txp','FontB0001.txp'):
   p,n=o[name]
   assert struct.unpack_from('<HHH',r,p)==(512,512,16)
   addr=p+16;aligned=addr&~15
   palettes[name]=dict(offset=hex(p),remainder=p%16,clut_addr=hex(addr),aligned_addr=hex(aligned),intended_rgba=list(r[addr:addr+4]),aligned_read_rgba=list(r[aligned:aligned+4]))
  result[Path(iso).name]=palettes
assert result['A09J.iso']['FontB0000.txp']['aligned_read_rgba']==[0,255,255,255]
assert result['A09K.iso']['FontB0000.txp']['aligned_read_rgba']==[255,255,255,0]
assert result['A09K.iso']==result['A09I.iso']
Path('QA_PALETTE.json').write_text(json.dumps(result,indent=2))
print('PASS CLUT')
