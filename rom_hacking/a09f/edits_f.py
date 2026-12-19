#!/usr/bin/env python3
"""A09F: preventive fixes for measured text layout, preserving all unaffected strings and assets."""
import sys,json,struct,hashlib,mmap
from pathlib import Path
from fit import make_fit
from itemfit import make_item_helper
from audit_regressions import iso_files, db_records
from lzs_core import dec,start,lzs_replay
import re
P=Path(__file__).resolve().parent
BASE='1535d53ca0e92077210b4b7b9596c5d75b08d5f098697d66b0aef37b74143bc1'
BIAS=0x8803fac
def main():
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
  assert hashlib.sha256(iso).hexdigest()==BASE
  eb,el=iso_files(iso)['/PSP_GAME/SYSDIR/EBOOT.BIN'];original=iso[eb:eb+el];e=bytearray(original);records=[]
  def word(a,b,c,why):
   off=a-BIAS;assert struct.unpack_from('<I',e,off)[0]==b,hex(a);struct.pack_into('<I',e,off,c)
   records.append({'address':hex(a),'before':hex(b),'after':hex(c),'reason':why})
  text_edits=[]
  # Same visible labels as the stat atlas: NV and CONTRA.
  for at,old,new in [(0x21bf98,b'LV',b'NV'),(0x29d798,b'LV',b'NV'),
                     (0x22b200,b'\x01\x7f\x1dpersonaje con un valor de COUNTER de 1 puede',b'\x01\x7f\x1dpersonaje con un valor de CONTRA de 1 puede'),
                     (0x2aca00,b'\x01\x7f\x1dpersonaje con un valor de COUNTER de 1 puede',b'\x01\x7f\x1dpersonaje con un valor de CONTRA de 1 puede')]:
   assert e[at:at+len(old)]==old
   e[at:at+len(old)]=new.ljust(len(old),b'\0');text_edits.append({'resource':'EBOOT.BIN','offset':hex(at),'term':'LV->NV' if old==b'LV' else 'COUNTER->CONTRA'})
  # Seven Bolsa, five Almacén, one Pronóstico, one Bolsa de sobornos.
  center=[0x88d03ac,0x88ddfe4,0x891ba08,0x891ba74,0x893d13c,0x893d9f0,0x894d188,0x894d1f8,0x89553ec,0x895545c,0x8956914,0x8956984,0x89584c4,0x8958534]
  for a in center:word(a,0x0e2448e8,0x0e2448a0,'Use exact proportional width for centered header')
  # The unit pane uses x=15+4 in all ten direct callers; 442 ends at x461.
  word(0x890e9dc,0x2407015a,0x240701ba,'Description pane width 346 -> 442 (native screen right margin)')
  word(0x890e9fc,0x24070154,0x240701b4,'Description title inner width 340 -> 436')
  # Replace exactly the old authenticated helper and its adjacent zero padding.
  off=0x38bff0;end=0x38c738;old,_,_=make_item_helper(0x8d47370,original)
  assert original[off:off+len(old)]==old and not any(original[off+len(old):end])
  helper,labels,table=make_fit(0x8d47370,e);assert len(helper)==end-off and labels['item_header']==0x8d47370
  e[off:end]=helper
  def redirect(a,entry,why):word(a,0x0e22a138,0x0c000000|((labels[entry]>>2)&0x3ffffff),why)
  for a in (0x890ea70,0x890eaa0,0x890ead0):redirect(a,'wide_fit','Fit only descriptions exceeding 426px in expanded unit pane')
  for a in (0x890eb98,0x890ec60):redirect(a,'short_fit','Fit auxiliary unit description rows in original 346px panes')
  for a in (0x8911638,0x89116a4,0x8911720,0x8911794):redirect(a,'wide_fit','Fit help text in verified 442px bars; reserve side margins')
  # Skill list name begins +8, gauge begins +135. Reserve 7px margin.
  redirect(0x890daf8,'list_fit','Fit technique names before their progress/gauge column')
  # Specialist names begin +226; count is right-aligned at +424.
  # Six 8px digits plus 5px clearance leave 145px for the name.
  for a in (0x8910a98,0x8910ac8):redirect(a,'item_fit','Fit specialist name, preserve independent count column')
  (P/'eboot_f.elf').write_bytes(e)
  if e==original:raise RuntimeError('no changes')
  diff=[i for i,(a,b) in enumerate(zip(original,e)) if a!=b];p=0;patches=[]
  while p<len(diff):
   q=p+1
   while q<len(diff) and diff[q]-diff[q-1]<=16:q+=1
   a=diff[p];z=diff[q-1]+1;name=f'patch_{eb+a}.bin';(P/name).write_bytes(e[a:z]);patches.append([eb+a,name]);p=q
  # Fixed-format DB entries and judgment strings: same-length substitutions.
  files=iso_files(iso)
  pat=re.compile(rb'(?<![A-Za-z0-9_])LV(?![A-Za-z0-9_])')
  for key,desc_end,next_file,member,expected in [
      ('START_JP.LZS',52920,516653056,'InProgramTxtDB.dat',7),
      ('START_VM_JP.LZS',53108,519602176,'judgment.dat',3)]:
   at,sz=files['/PSP_GAME/USRDIR/'+key];packed=iso[at:at+sz];raw=dec(packed);target=bytearray(raw)
   pos=16+32*struct.unpack_from('<I',raw)[0]
   for name,b in start(raw):
    if name==member:
     if name=='InProgramTxtDB.dat':
      rows=db_records(b);new=bytearray(b);q=8;count=0
      for i,row in enumerate(rows):
       z,n=pat.subn(b'NV',row);new[q:q+len(row)]=z;q+=len(row)+2
       if n:text_edits.append({'resource':name,'id':i,'term':'LV->NV','count':n});count+=n
     else:
      new=bytearray(b);count=0
      for match in pat.finditer(b):
       p=match.start();a=b.rfind(b'\0',max(0,p-90),p)+1;z=b.find(b'\0',p,min(len(b),p+120));r=b[a:z]
       if z>=0 and sum(32<=c<127 for c in r)>.68*len(r):
        new[p:p+2]=b'NV';text_edits.append({'resource':name,'offset':hex(p),'term':'LV->NV','count':1});count+=1
     assert count==expected and len(new)==len(b)
     target[pos:pos+len(b)]=new
    pos+=len(b)
   assert pos==len(raw)
   z=lzs_replay(packed,bytes(target));assert dec(z)==target and len(z)<=next_file-at
   assert iso[desc_end:desc_end+8]==struct.pack('<I',sz)+struct.pack('>I',sz)
   for o,data in [(at,z),(desc_end,struct.pack('<I',len(z))+struct.pack('>I',len(z)))]:
    name=f'patch_{o}.bin';(P/name).write_bytes(data);patches.append([o,name])
  (P/'patches.json').write_text(json.dumps(patches))
  (P/'edits.json').write_text(json.dumps({'mips':records,'terminology':text_edits,'helper_bytes':len(helper),'helper_entries':{k:hex(v) for k,v in labels.items()},'table_entries':len(table),'narrow_names':{'item_callers':7,'skill_callers':1,'cap':120},'specialist_callers':2,'preserved':'all graphic assets and unaffected text remain unchanged; EBOOT, START_JP and START_VM only'},indent=2))
  print('PASS',len(records),'instructions',len(helper),'helper bytes',len(diff),'changed bytes')
if __name__=='__main__':main()
