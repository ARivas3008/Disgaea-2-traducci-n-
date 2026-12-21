#!/usr/bin/env python3
"""A09M: retain the exact native capital glyph body; adapt only diacritics inside FontB cells."""
import hashlib,struct,sys,mmap,pathlib,zipfile,collections,subprocess,tempfile,shutil,json,string
import numpy as np
from PIL import Image
P=pathlib.Path
sys.path[:0]=['../a09e','..']
from native_b import dec,start,nis,decode,sw,lzs_replay
from inspect_iso import tree
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE='b3048f6bcb33b1c34dfc83170300afa8612e526683aa46eccd26bc9016ebfdce'
DLC='5b6c43abf5fc09d5dbddb53e69502d8bfb21dc779bf3e210bcaacf923f59f6fe'
CHARS=list(zip('ÁÉÍÓÚÑÜ','AEIOUNU',[0x45,0x46,0x47,0x48,0x49,0x4b,0x4d]))
NAMES=['fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp']
def alias(c):
 i=string.printable.index(c);return 0x2360+0x5c+i+int(0x5c+i>=0x7f)
def metric(s,q):return tuple(struct.unpack_from('<H',s[n],2*q)[0] for n in NAMES[:2])
def cell(pages,g):
 p,i=divmod(g,1296);y,x=divmod(i,36);return pages[p][14*y:14*y+14,14*x:14*x+14]
def bb(g):
 y,x=np.nonzero(g);return [int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(y) else None
def font_fix(raw):
 s=dict(start(raw));pages=[decode(s[n],True)[1] for n in NAMES[2:]];p=[a.copy() for a in pages];report=[]
 for c,b,trail in CHARS:
  g,m=metric(s,alias(b));gg,mm=metric(s,0x2360+trail)
  assert m==mm and metric(s,ord(b)-31)==(g,m)
  normal=cell(pages,g);old=cell(pages,gg);dst=cell(p,gg)
  assert bb(normal)[1:4:2]==[1,12] and not normal[0].any() and not normal[13].any()
  assert bb(old[4:])[1:4:2]==[0,8] and not old[3].any() and not old[13].any()
  dst[:]=0
  # 14-row native tiles: two rows for the mark, twelve for the unscaled body.
  # One-row baseline displacement is intentional: preserve all body indices, with no renderer hook.
  dst[2:14]=normal[1:13]
  if c=='Ü':dst[:2]=old[1:3]
  else:
   dst[0]=np.maximum(old[0],old[1]//2)
   dst[1]=np.maximum(old[2],old[1]//2)
  assert np.array_equal(dst[2:14],normal[1:13])
  assert bb(dst[2:14])[1:4:2]==[0,11] and dst[0].any() and dst[1].any()
  assert bb(dst)[0]==bb(normal)[0] and bb(dst)[2]<=15-(m>>8)-1
  report.append(dict(character=c,base=b,glyph=gg,metric=hex(m),body_before=9,body_after=12,body_plain=12,baseline_plain=12,baseline_after=13,advance_px=15-(m>>8),native_body_sha256=sha(normal[1:13].tobytes()),new_body_sha256=sha(dst[2:14].tobytes()),old_hash=sha(old.tobytes()),new_hash=sha(dst.tobytes())))
 # Pixel-exact proof that all non-target cells are untouched. Keep TXP header/CLUT intact.
 allowed=p[1].copy()
 for c,b,trail in CHARS:
  g,_=metric(s,0x2360+trail);cell([p[0],allowed],g)[:]=cell(pages,g)
 assert np.array_equal(allowed,pages[1]) and np.array_equal(p[0],pages[0])
 n=NAMES[-1];old=s[n];new=old[:1040]+sw(p[1],4)
 assert len(new)==len(old) and new[:1040]==old[:1040] and np.array_equal(decode(new,True)[1],p[1])
 # Native member extent and archive header remain exactly unchanged.
 count=struct.unpack_from('<I',raw)[0];pos=16+32*count
 for name,data in start(raw):
  if name==n:break
  pos+=len(data)
 assert raw[pos:pos+len(old)]==old
 target=raw[:pos]+new+raw[pos+len(old):]
 assert dict(start(target))=={**s,n:new}
 return target,report,sha(old),sha(new)
def repack(blob):
 raw=dec(blob);target,rep,h0,h1=font_fix(raw)
 new=lzs_replay(blob,target)
 # Keep stored physical length, avoiding changes in neighboring members / loaders.
 if len(new)!=len(blob):
  with tempfile.TemporaryDirectory() as td:
   a=P(td)/'target.raw';b=P(td)/'replay.lzs';c=P(td)/'exact.lzs';a.write_bytes(target);b.write_bytes(new)
   assert len(new)>len(blob),(len(new),len(blob))
   subprocess.run([str(P('exact_lzs').resolve()),str(a),str(b),str(c),str(len(blob))],check=True)
   new=c.read_bytes()
 assert len(new)==len(blob) and dec(new)==target
 return new,rep,h0,h1
def main():
 with open('A09L.iso','rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  assert sha(m)==BASE;t=tree(m);o,n=t['/PSP_GAME/USRDIR/START_JP.LZS'];old=m[o:o+n]
  new,rep,h0,h1=repack(old)
  out=P('A09M.iso');shutil.copyfile('A09L.iso',out)
  with out.open('r+b') as w:w.seek(o);w.write(new)
  with out.open('rb') as w,mmap.mmap(w.fileno(),0,access=mmap.ACCESS_READ) as v:
   assert tree(v)==t and v[:o]==m[:o] and v[o:o+n]==new and v[o+n:]==m[o+n:]
   iso_sha=sha(v);assert len(v)==len(m)
  print('ISO PASS',iso_sha,flush=True)
  # 18 files contain five unique variants. Reuse the same corrected font, preserving lengths and all other data.
  cache={};dlc=[];dest=P('/mnt/data');dest.mkdir(parents=True,exist_ok=True)
  z=next(P('inputs').glob('*.zip'))
  assert sha(z.read_bytes())==DLC
  with zipfile.ZipFile(z) as src,zipfile.ZipFile(dest/'Disgaea2_A09M_DLC_ES_18_EDAT.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as dst:
   for name in src.namelist():
    b=src.read(name);h=sha(b)
    if name.endswith('.EDAT'):
     if h not in cache:
      nmember=struct.unpack_from('<I',b,12)[0];offset=size=None
      for i in range(nmember):
       p=16+44*i
       if b[p:p+32].split(b'\0')[0].lower()==b'start_jp.lzs':offset,size=struct.unpack_from('<II',b,p+32)
      assert offset is not None
      old=b[offset:offset+size];fix,r,x,y=repack(old);assert (r,x,y)==(rep,h0,h1)
      v=b[:offset]+fix+b[offset+size:];assert len(v)==len(b)
      assert dict(nis(v))=={**dict(nis(b)),'start_jp.lzs':fix}
      cache[h]=v
      print('DLC variant PASS',name,flush=True)
     v=cache[h];dlc.append(dict(file=name,before=h,after=sha(v),size_unchanged=True));dst.writestr(name,v)
    else:dst.writestr(name,b)
  assert len(dlc)==18
  with zipfile.ZipFile(dest/'Disgaea2_A09M_DLC_ES_18_EDAT.zip') as dst:
   assert dst.testzip() is None
   for q in dlc:assert sha(dst.read(q['file']))==q['after']
  qa=dict(base_sha256=BASE,iso_sha256=iso_sha,font_before=h0,font_after=h1,changes=rep,iso_extent_preserved=True,other_iso_bytes_preserved=True,all_other_font_pixels_preserved=True,ftd_fnt_palette_unchanged=True,dlc_variants=len(cache),dlc=dlc,baseline_note='Accented uppercase body shifted down exactly one native pixel to fit 12 ink rows plus two diacritic rows in 14-row cell. No global glyph metrics or executable changes.',runtime_certified=False)
  P('QA_FONT.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
  print('PASS',len(dlc),len(cache),flush=True)
if __name__=='__main__':main()
