#!/usr/bin/env python3
"""A09AO preventive TALK bank identity validation. Requires exact A09AN, JP ISO.
No game text or assets are shipped in this source. Assembly is native MIPS.
"""
from pathlib import Path
import struct,hashlib,json,mmap,sys,zipfile,re,collections
from disk_bank import I,A,J,shift,R
from build_a09an import compose,windows,sha,ROOT,OUTPUT,N as AN,Z as DLC,JP_SHA,iso_files
from native_b import start,dec,nis
from test_asm import records
BASE=0x08d3fca0; OFF=0x189a20; END=0x189c54; BANK=0x392800; COUNT=0x2990; TAG=0xa09a0000
AN_SHA='ed3fd116e8c9ee7978cebc0350b940bd891e1707c05caa87e7169e0bbf33622c'; AN_PATCH='92547d9c2e7c9eb9c4d6831633547ae0d57edb4a50ab599c38b19320c3a97665'
NAME='Disgaea2_RC13D_P21_A09AO_FULL_ISO_Experimental.xdelta'

def reader():
 c=[];labels={};fix=[]
 def e(w):c.append(w)
 def at(s):labels[s]=BASE+4*len(c)
 def br(op,rs,rt,s,d=0):fix.append((len(c),op,rs,rt,s));e(0);e(d)
 def go(s,d=0):br(4,'zero','zero',s,d)
 def add(r,s,n):return I(9,r,s,n)
 def lw(r,s,o):return I(35,r,s,o)
 def sw(r,s,o):return I(43,r,s,o)
 def mov(r,s):return A(33,r,s)
 def li(r,n):e(I(15,r,'zero',n>>16));e(I(13,r,r,n&65535))
 def call(a,d=0):e(J(a,3));e(d)
 regs='at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 t8 t9 ra'.split()
 e(add('sp','sp',-112))
 for j,r in enumerate(regs):e(sw(r,'sp',4*j))
 e(A(16,'t0'));e(sw('t0','sp',72));e(A(18,'t0'));e(sw('t0','sp',76))
 # Same per-context slot and fixed 128-byte buffer, no new allocation.
 li('t0',0x08d3fbe0);e(A(35,'t0','t1','t0'));e(add('t2','zero',12));e(A(27,'zero','t0','t2'));e(A(18,'t0'));e(shift('t0','t0',7));li('t2',0x08d3ff00);e(A(33,'t0','t0','t2'));e(sw('t0','sp',80))
 e(shift('a2','t4',7));li('t0',BANK);e(A(33,'a2','a2','t0'));e(sw('a2','sp',92));e(add('t0','zero',2));e(sw('t0','sp',96))
 at('retry');li('a0',0x08d3fed4);e(add('a1','zero',1));call(0x08964af0,mov('a2','zero'));br(1,'v0','zero','bad',sw('v0','sp',84))
 e(mov('a0','v0'));e(lw('a2','sp',92));e(mov('a3','zero'));e(mov('a1','zero'));call(0x08964af8,mov('t0','zero'))
 # Exact 64-bit seek result, not merely nonnegative.
 e(lw('t0','sp',92));br(5,'v0','t0','close_bad');br(5,'v1','zero','close_bad')
 e(lw('a0','sp',84));e(lw('a1','sp',80));call(0x08964aa8,add('a2','zero',128));e(sw('v0','sp',88));call(0x08964ac0,lw('a0','sp',84))
 e(lw('t0','sp',88));e(add('t1','zero',128));br(5,'t0','t1','bad',lw('t0','sp',80))
 # Each row has a unique identity word in previously unused padding.
 e(lw('t1','t0',124));e(lw('t2','sp',44));e(I(15,'t3','zero',TAG>>16));e(A(37,'t2','t2','t3'));br(5,'t1','t2','bad',I(37,'t1','t0',0))
 e(add('t2','zero',0x7f01));br(5,'t1','t2','bad',I(36,'t1','t0',2));e(add('t2','zero',0x1d));br(5,'t1','t2','bad',add('t4','t0',3))
 e(mov('t5','t4'));e(add('t2','zero',121))
 at('scan');e(I(36,'t1','t5',0));br(4,'t1','zero','finish',add('t2','t2',-1));br(5,'t2','zero','scan',add('t5','t5',1));go('bad')
 at('close_bad');call(0x08964ac0,lw('a0','sp',84))
 at('bad');e(lw('t0','sp',96));e(add('t0','t0',-1));br(5,'t0','zero','retry',sw('t0','sp',96))
 # Fail closed: never render another valid but unrelated row.
 e(lw('t0','sp',80));li('t1',0x3f1d7f01);e(sw('t1','t0',0));e(I(40,'zero','t0',4));e(add('t4','t0',3));e(add('t5','t0',4));li('t0',0x08d40700);e(lw('t1','t0',0));e(add('t1','t1',1));e(sw('t1','t0',0))
 at('finish');e(sw('t4','sp',44));e(sw('t5','sp',48));e(lw('t0','sp',72));e(A(17,'zero','t0'));e(lw('t0','sp',76));e(A(19,'zero','t0'))
 for j,r in enumerate(regs):e(lw(r,'sp',4*j))
 e(add('sp','sp',112));e(J(0x08d3fae4));e(add('t0','a1',6)) # resume after precisely this token
 # Previously trampoline stored owner here. Keep that semantics before jumping.
 # Reuse existing continuation 08d3fec4 instead, which writes owner and computes resume.
 c[-2]=J(0x08d3fec4);c[-1]=0
 for i,op,rs,rt,s in fix:c[i]=I(op,rt,rs,(labels[s]-(BASE+4*i+4))//4)
 out=struct.pack('<%dI'%len(c),*c);assert len(out)<=0x224,(len(out),0x224)
 return out.ljust(0x224,b'\0'),labels,len(out)

def patch_elf(e):
 assert len(e)==BANK+COUNT*128 and e[OFF:OFF+4]==bytes.fromhex('90ffbd27')
 code,labels,n=reader();a=bytearray(e);a[OFF:OFF+0x224]=code
 # Preserve 08d3fec4 continuation, path, all other routines, and row contents.
 assert a[OFF+0x224:END]==e[OFF+0x224:END]
 for i in range(COUNT):
  p=BANK+i*128;row=e[p:p+128];assert row[:3]==b'\x01\x7f\x1d' and 3<row.index(0)<124 and not any(row[row.index(0):]);struct.pack_into('<I',a,p+124,TAG|i)
  assert a[p:p+124]==row[:124]
 return bytes(a),{'reader_bytes':n,'rows_tagged':COUNT,'labels':labels,'max_original_row_nul':max(e[BANK+i*128:BANK+(i+1)*128].index(0) for i in range(COUNT))}

TOKEN=re.compile(rb'\x01\x7f\x1a([\x20-\x7e]{3})\x00')
def ids(b):return [sum((c-32)*95**(2-j) for j,c in enumerate(m[1])) for m in TOKEN.finditer(b)]
def audit_tables(members):
 stats={};unique=set();groups=0;nonconsecutive=0;bad=[]
 for name,b in members:
  if not re.fullmatch(r'talk\d+(?:_jp)?\.dat',name,re.I):continue
  recs=records(b);count=0;ng=0;nn=0
  for ev,r in recs:
   matches=list(TOKEN.finditer(r));rr=[sum((c-32)*95**(2-j) for j,c in enumerate(m[1])) for m in matches];count+=len(rr);unique.update(rr)
   bad.extend((name,ev,i) for i in rr if i>=COUNT)
   for i in range(1,len(matches)):
    if r[matches[i-1].end():matches[i].start()] in (b'',b'\x02'):
     ng+=1;nn+=rr[i]!=rr[i-1]+1
  stats[name]={'records':len(recs),'references':count,'adjacent_row_pairs':ng,'nonconsecutive_ids':nn};groups+=ng;nonconsecutive+=nn
 assert not bad,bad
 return {'tables':stats,'unique_ids':len(unique),'references':sum(x['references'] for x in stats.values()),'adjacent_row_pairs':groups,'nonconsecutive_ids':nonconsecutive}

def main():
 prev=OUTPUT/AN;delta=prev.read_bytes();assert sha(delta)==AN_PATCH;parent=ROOT/'A09AN.iso'
 with parent.open('rb') as fp,mmap.mmap(fp.fileno(),0,access=mmap.ACCESS_READ) as iso:
  assert sha(iso)==AN_SHA;files=iso_files(iso);pos,size=files['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=iso[pos:pos+size];new,qa=patch_elf(e)
  import native_b
  members=[]
  for name,(p,n) in files.items():
   if name.rsplit('/',1)[-1].startswith('START_') and name.endswith('.LZS'):
    members.extend(start(dec(iso[p:p+n])))
   if name.endswith('SCRIPTPACK.DAT') or name.endswith('SCRIPTPACK.DAT;1'):
    members.extend(nis(iso[p:p+n]))
  qa['iso_audit']=audit_tables(members);print('ISO AUDIT',json.dumps(qa['iso_audit']),flush=True)
  qa['dlc_audit']={};cache={}
  with zipfile.ZipFile(OUTPUT/DLC) as z:
   assert len(z.namelist())==18
   for name in z.namelist():
    co=dict(nis(z.read(name)));s=co['start_jp.lzs'];h=sha(s)
    if h not in cache:cache[h]=audit_tables(start(dec(s)))
    qa['dlc_audit'][name]=h
  qa['dlc_variants']=cache;qa['dlc_sha256']=sha((OUTPUT/DLC).read_bytes())
  # Overlay only changed EBOOT bytes on the original-source cumulative patch.
  changes=[(pos+OFF,new[OFF:OFF+0x224]),(pos+BANK,new[BANK:])];patch=compose(delta,changes);(OUTPUT/NAME).write_bytes(patch)
  with (ROOT/'JP.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as src,(ROOT/'A09AO.iso').open('wb') as out:
   assert sha(src)==JP_SHA;target=hashlib.sha256();total=0
   for win in windows(patch):
    for t,n,o,s in win:
     actual=patch[o:o+n] if o is not None else src[s:s+n];expected=bytearray(iso[t:t+n]);assert len(expected)==n
     for p,z in changes:
      l=max(t,p);r=min(t+n,p+len(z))
      if l<r:expected[l-t:r-t]=z[l-p:r-p]
     assert actual==expected,(t,n);target.update(actual);out.write(actual);total+=n
  qa.update(version='A09AO',source_sha256=JP_SHA,parent_sha256=AN_SHA,target_sha256=target.hexdigest(),xdelta_sha256=sha(patch),xdelta_bytes=len(patch),iso_bytes=total,other_bytes_identical=True)
 (OUTPUT/'A09AO_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print('DONE',qa['target_sha256'],flush=True)
if __name__=='__main__':main()
