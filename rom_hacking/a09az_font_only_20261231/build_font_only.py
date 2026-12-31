#!/usr/bin/env python3
"""A09AZ typography-only transplant onto authentic Japanese ULJS00183.
Inputs locally owned JP.iso, reconstructed A09AZ.iso, and independently verified
decrypted JP ELF. The script contains no extracted game assets or translated bank.
"""
import argparse, hashlib, json, mmap, pathlib, shutil, struct, subprocess, sys
P=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(P),str(P.parent)]
from start_jp_tool import decode, assets, index
from iso9660 import iso_files
from compose import encode_window
from vcdiff import windows
JP_HASH='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
AZ_HASH='2d14661468e68f0f4097aadb73fbe6ec519b1c1c5ed182ab60576402c45834e4'
ELF_HASH='630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77'
FN=('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp')
E='/PSP_GAME/SYSDIR/EBOOT.BIN'; S='/PSP_GAME/USRDIR/START_JP.LZS'
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def word(b,p):return struct.unpack_from('<I',b,p)[0]
def words(*a):return struct.pack('<%dI'%len(a),*a)
def J(a,link=False):return (0x0c000000 if link else 0x08000000)|((a>>2)&0x3ffffff)
def I(op,rs,rt,im):return op<<26|rs<<21|rt<<16|(im&65535)
def elfsegments(b):
 ph=word(b,28);n=struct.unpack_from('<H',b,44)[0]
 return [struct.unpack_from('<8I',b,ph+i*32) for i in range(n)]
def vaoff(b,a,n=4):
 matches=[o+a-v for t,o,v,p,f,m,fl,al in elfsegments(b) if t==1 and v<=a and a+n<=v+f]
 assert len(matches)==1,(hex(a),n);return matches[0]
def readva(b,a,n):p=vaoff(b,a,n);return b[p:p+n]
def build_elf(j,z):
 assert sha(j)==ELF_HASH
 o=bytearray(j);changed=[]
 def put(a,b,why):
  p=vaoff(j,a,len(b));before=j[p:p+len(b)]
  o[p:p+len(b)]=b
  changed.append(dict(va=hex(a),size=len(b),reason=why,old_sha256=sha(before),new_sha256=sha(b)))
 def copy(a,n,why):put(a,readva(z,a,n),why)
 # Do not include the ~@ bank resolver, resource loader, UI dimensions, row stride or text pointers.
 # Simplify source-byte dispatch, keeping native end-of-string semantics and A09Z mapping.
 start=0x08d3f800; drawmap=0x08d4aec0;cleanup=start+0x30
 # save only the two caller-temp registers used by A09Z mapping. On NUL increment fp
 # exactly as the original branch delay did, then take the original epilogue.
 boot=words(I(9,29,29,-16),I(43,29,8,0),I(43,29,9,4),I(36,30,18,0),
            I(5,18,0,5),0,I(9,30,30,1),I(35,29,8,0),I(35,29,9,4),J(0x088a9d3c),I(9,29,29,16),0,
            I(35,29,8,0),I(35,29,9,4),J(0x088a8bf8),I(9,29,29,16))
 # branch at word4 -> word10 would be wrong; target explicitly word 16
 boot=bytearray(boot);struct.pack_into('<I',boot,16,I(5,18,0,11))
 boot.extend(words(J(drawmap),0))
 assert len(boot)==72
 # Current A09Z primary mapping original exit is a bank-specific stack restore.
 # Redirect it to equivalent two-register cleanup above, no bank.
 m=bytearray(readva(z,drawmap,0x08d4b10c-drawmap))
 assert word(m,0x78)==J(0x08d44638);struct.pack_into('<I',m,0x78,J(cleanup))
 # Keep exact A09AZ FTD proportional advances, renderer-space calculation,
 # kerning classes and matrix, and A09S baseline hook.
 blocks=[(start,bytes(boot),'standalone input dispatch; no text-bank resolver'),
         (0x08d40704,readva(z,0x08d40704,68),'accent baseline'),
         (0x08d43690,readva(z,0x08d43690,0x08d44380-0x08d43690),'advance, space, optical pairs, classes and packed matrix'),
         (drawmap,bytes(m),'52 fullwidth Latin mappings for draw/measure/lookahead and editor cursor')]
 put(0x088a8bec,words(J(start),0),'standalone Latin input dispatch')
 copy(0x088a7f78,4,'baseline Y adjustment')
 copy(0x088a8c04,24,'word spacing')
 copy(0x088a9c58,8,'period glyph selection')
 copy(0x088a9c6c,12,'hyphen and other ASCII glyph selection')
 put(0x088a9d1c,words(J(0x08d43690),0),'proportional advance and optical kerning without bank')
 copy(0x08912214,0x089123a0-0x08912214,'exact current measurement and width table')
 copy(0x0892d2d4,4,'name editor proportional cursor')
 # Only pure width-measurement call redirects (not contextual numeric or layout wrappers).
 for p in range(0x54,0x160aec,4):
  if word(j,p)==J(0x089123a0,True) and word(z,p)==J(0x08912280,True):
   put(0x08804000+p-0x54,words(J(0x08912280,True)),'use same proportional measurement at caller')
 end=max(a+len(b) for a,b,_ in blocks)
 put(0x08814008,words(I(15,0,2,(end+0x8000)>>16),I(9,2,2,end&65535)),'reserve injected native code space')
 # Append only four small PT_LOAD segments at their proven native addresses.
 segs=elfsegments(j);assert len(segs)==1
 for a,b,why in blocks:
  while len(o)%16:o.append(0)
  off=len(o);o.extend(b);segs.append((1,off,a,0,len(b),len(b),5,16))
 while len(o)%16:o.append(0)
 ph=len(o);o.extend(b''.join(struct.pack('<8I',*s) for s in segs))
 struct.pack_into('<I',o,28,ph);struct.pack_into('<H',o,44,len(segs))
 for x,y in zip(sorted(segs,key=lambda s:s[2]),sorted(segs,key=lambda s:s[2])[1:]):assert x[2]+x[5]<=y[2]
 assert len(o)<0x1a0000-0x10000
 # Manifest of all main-segment changes; original data section exactly unchanged.
 assert o[0x1620c0:0x188f04]==j[0x1620c0:0x188f04]
 for a,b,_ in blocks:assert readva(o,a,len(b))==b
 return bytes(o),changed,[dict(va=hex(a),bytes=len(b),sha256=sha(b),reason=w) for a,b,w in blocks]
def dirrec(raw,off,size):
 assert off%2048==0
 pat=struct.pack('<I',off//2048)+struct.pack('>I',off//2048)+struct.pack('<I',size)+struct.pack('>I',size)
 p=raw.find(pat,0,0x10000);assert p>=2 and raw.find(pat,p+1,0x10000)<0
 return p
def both(off,size):return struct.pack('<I',off//2048)+struct.pack('>I',off//2048)+struct.pack('<I',size)+struct.pack('>I',size)
def run(jp,az,clean,out,encoder):
 out.mkdir(exist_ok=False)
 assert filehash(jp)==JP_HASH and filehash(az)==AZ_HASH
 j=clean.read_bytes();assert sha(j)==ELF_HASH
 with jp.open('rb') as jf, az.open('rb') as zf,mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(zf.fileno(),0,access=mmap.ACCESS_READ) as z:
  ja,za=iso_files(a),iso_files(z)
  def file(m,t,n):p,l=t[n];return m[p:p+l]
  e,sites,segments=build_elf(j,file(z,za,E))
  origstart=file(a,ja,S);orig=decode(origstart);source=assets(orig);font=assets(decode(file(z,za,S)))
  raw=bytearray(orig)
  for n in FN:
   x,y=index(orig)[n];assert y-x==len(font[n]);raw[x:y]=font[n]
  modified=assets(raw)
  assert set(source)==set(modified)
  assert all(modified[n]==(font[n] if n in FN else source[n]) for n in source)
  paths=[out/'orig.raw',out/'orig.lzs',out/'font.raw',out/'font.lzs',out/'orig.check.lzs']
  for p,b in zip(paths,(orig,origstart,raw)):p.write_bytes(b)
  subprocess.run([str(encoder),str(paths[0]),str(paths[1]),str(paths[4])],check=True)
  assert paths[4].read_bytes()==origstart
  subprocess.run([str(encoder),str(paths[2]),str(paths[1]),str(paths[3])],check=True)
  st=paths[3].read_bytes();assert decode(st)==raw
  ep,el=ja[E];sp,sl=ja[S];assert ep+len(e)<=min(p for p,n in ja.values() if p>ep)
  start_new=(len(a)+2047)//2048*2048
  pad=(-len(st))%2048;total=start_new+len(st)+pad
  es=dirrec(a,ep,el);ss=dirrec(a,sp,sl)
  changes=[(16*2048+80,struct.pack('<I',total//2048)+struct.pack('>I',total//2048)),
           (es,both(ep,len(e))),(ss,both(start_new,len(st))),(ep,e)]
  changes.sort()
  # VCDIFF standard COPY/ADD windows. Appended START reuses identical original compressed portions.
  dest=out/'Disgaea2_A09AZ_SOLO_FUENTE_JP.xdelta'
  def win(f,l,r):
   cur=l;parts=[]
   for pos,b in changes:
    end=pos+len(b)
    if end<=l:continue
    if pos>=r:break
    x=max(l,pos);y=min(r,end)
    if x>cur:parts.append(('copy',x-cur,cur))
    parts.append(('add',y-x,b[x-pos:y-pos]));cur=y
   if cur<r:parts.append(('copy',r-cur,cur))
   f.write(encode_window(parts))
  with dest.open('wb') as f:
   f.write(bytes.fromhex('d6c3c40000'))
   for l in range(0,len(a),8<<20):win(f,l,min(len(a),l+(8<<20)))
   if start_new>len(a):f.write(encode_window([('add',start_new-len(a),bytes(start_new-len(a)))]))
   # The LZS header length changed; prefix after byte 16 and suffix are exact source copies.
   pre=16
   while pre<min(len(st),len(origstart)) and st[pre]==origstart[pre]:pre+=1
   suf=0
   while suf<min(len(st)-pre,len(origstart)-pre) and st[-suf-1]==origstart[-suf-1]:suf+=1
   parts=[('add',16,st[:16]),('copy',pre-16,sp+16),('add',len(st)-pre-suf,st[pre:len(st)-suf])]
   if suf:parts.append(('copy',suf,sp+len(origstart)-suf))
   if pad:parts.append(('add',pad,bytes(pad)))
   f.write(encode_window([x for x in parts if x[1]]))
  # Apply delta independently and verify every mapped ISO member.
  tgt=out/'FONT_ONLY.iso'
  d=dest.read_bytes()
  with tgt.open('wb') as g:
   for w in windows(d):
    for pos,n,add,source_off in w:
     assert g.tell()==pos
     g.write(d[add:add+n] if add is not None else a[source_off:source_off+n])
  with tgt.open('rb') as tf,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as t:
   tt=iso_files(t);assert set(tt)==set(ja) and len(t)==total
   assert file(t,tt,E)==e and file(t,tt,S)==st
   for name in ja:
    if name in (E,S):continue
    assert ja[name]==tt[name],name
    p,l=ja[name]
    for cur in range(p,p+l,4<<20):
     en=min(p+l,cur+(4<<20));assert a[cur:en]==t[cur:en],name
   # All original physical bytes outside the four declared metadata/executable intervals stay equal.
   cur=0
   for pos,b in changes+[(len(a),b'')]:
    for x in range(cur,pos,4<<20):assert a[x:min(pos,x+(4<<20))]==t[x:min(pos,x+(4<<20))]
    assert t[pos:pos+len(b)]==b;cur=pos+len(b)
   assert t[start_new:start_new+len(st)]==st
   report=dict(source_iso_sha256=JP_HASH,donor_iso_sha256=AZ_HASH,original_decrypted_elf_sha256=ELF_HASH,
    target_sha256=sha(t),target_bytes=len(t),patch_sha256=sha(d),patch_bytes=len(d),
    changed_files=[E,S],other_iso_members_identical=len(ja)-2,other_start_members_identical=len(source)-4,
    native_font_hashes={n:sha(modified[n]) for n in FN},source_font_hashes={n:sha(source[n]) for n in FN},
    executable_sites=sites,isolated_segments=segments,start_old_bytes=len(origstart),start_new_bytes=len(st),
    original_physical_ranges_unchanged_outside_four_overlays=True,decoded_start_all_nonfont_members_exact=True,
    bank_resolver_included=False,language_text_changed=False,media_changed=False)
  (out/'QA_FONT_ONLY.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
  (out/'FONT_ONLY.elf').write_bytes(e)
  for p in paths:p.unlink()
  print(json.dumps({k:v for k,v in report.items() if k not in ('executable_sites','isolated_segments')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('jp','az','clean','out','encoder'):p.add_argument(n,type=pathlib.Path)
 a=p.parse_args();run(a.jp,a.az,a.clean,a.out,a.encoder.resolve())
