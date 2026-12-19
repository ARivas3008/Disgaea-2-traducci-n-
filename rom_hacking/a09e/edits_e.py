#!/usr/bin/env python3
"""Apply A09E verified-scope changes to an existing A09D ISO.
Inputs: exact A09D and the user's previously approved p004_sys5.png.
No generated graphics; no extraction distribution. Output is patch intervals.
"""
from pathlib import Path
import struct,json,mmap,sys,re,hashlib
import numpy as np
from PIL import Image
from native_b import dec,start,decode,lzs_replay,sw
from itemfit import make_item_helper
from talkfix import scriptpack_changes
from audit_regressions import iso_files,db_records,scan,width_upper,STAT,TOKEN
P=Path(__file__).resolve().parent
BASE='716d1918cdbbfe3631b6a689c52f4314ea39ed59b36c78f7495bf1461e61a2c0'
MANUAL='bece7a20ef23197bfc4aca1bff078ca079afc2473363ed7072e86e871277b157'
BIAS=0x08803fac
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
  assert sha(iso)==BASE
  files=iso_files(iso)
  eb,el=files['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=bytearray(iso[eb:eb+el])
  original_e=bytes(e);patches=[];instr=[];terms={};layout={}
  def patch(o,b):
   name=f'patch_{o}.bin';(P/name).write_bytes(b);patches.append([o,name])
  def word(a,old,new,reason):
   o=a-BIAS;v=struct.unpack_from('<I',e,o)[0];assert v==old,(hex(a),hex(v),hex(old))
   struct.pack_into('<I',e,o,new);instr.append(dict(va=hex(a),before=hex(v),after=hex(new),reason=reason))
  def replace_terms(name,b):
   b=bytearray(b);records=scan(name,b)['candidates'];ed=[]
   for row in records:
    p=int(row['record_offset'],16)
    if name=='EBOOT.BIN' and p<0x18f000:continue
    for item in row['tokens']:
     q=int(item['at'],16);old=item['before'].encode();new=STAT[old]
     assert b[q:q+len(old)]==old
     b[q:q+len(old)]=new;ed.append(q)
   terms[name]={'tokens':len(ed),'offsets':[hex(p) for p in ed]}
   return b
  e=replace_terms('EBOOT.BIN',e)
  for at,new in [(0x18fe70,b'Guerrero que jur\xf0C vencer al rey demonio Zenon.'),(0x18fee0,b'Pasional e impulsivo; odia mentiras y teme a chicas.'),(0x18ff50,b'Inflige m\xf0@s da\xf0Jo a enemigos de mayor nivel.')]:
   old=e[at:at+112].split(b'\0')[0];assert not any(e[at+len(old):at+112])
   w=width_upper(new,e);assert w<=330
   layout[hex(at)]={'old_upper_px':width_upper(old,e),'new_upper_px':w}
   e[at:at+112]=new.ljust(112,b'\0')
  # Replace inaccurate resource description ("poder mágico") with canonical PH.
  at=0x30f000;old=e[at:at+128].split(b'\0')[0]
  assert old.startswith(b'\x01\x7f\x1dconsumen PH')
  new=b'\x01\x7f\x1dconsumen PH (puntos de habilidad). Hay tres tipos:'
  assert len(new)<128
  e[at:at+128]=new.ljust(128,b'\0')
  # Proportional measurement already used on other localized screens.
  word(0x0891db50,0x0e2448e8,0x0e2448a0,'Center reward title with proportional metrics')
  # Compact Geo display: callsite 0x088c8b24 => x=19,y=12; both paths.
  # 320px leaves a 16px gap before the battle menu x=355. Color max 52px,
  # separate effects at +64; proportional fit helper limits exceptionally long effects.
  for a,old,new in [(0x0890f018,0x240700bd,0x24070140),
                    (0x0890f108,0x240700bd,0x24070140),
                    (0x0890f0a0,0x26a4001f,0x26a40040),
                    (0x0890f178,0x26a40027,0x26a40040)]:
   word(a,old,new,'Compact Geo width and separated columns')
  # Verified existing A08U fit-list entry, explicitly performs native proportional measurement.
  fit=0x08d47ab8
  assert struct.unpack_from('<II',e,0x38c738)==(0xa351eb2,0x240c00d5)
  for a in (0x0890f0bc,0x0890f190):
   word(a,0x0e22a138,0x0c000000|(fit>>2&0x3ffffff),'Fit full Geo effect including sign and percentage')
  # Map the native unresized user crop; same scale as TOTAL, baseline aligned.
  for a,old,new in [
   (0x088d6148,0x24020036,0x24020043),(0x088d6150,0x24020068,0x24020064),
   (0x088d6158,0x24020012,0x2402001b),(0x088d6180,0x240700e7,0x240700e0),
   (0x088d6188,0x2409004e,0x2409004b),(0x088d618c,0x240a001c,0x240a0024),
   (0x088d6194,0x00005821,0x240b0062),
   (0x08907c4c,0x240b009e,0x240b00ca),
   (0x088d6094,0x240700d2,0x240700ca),(0x088d60dc,0x240500d3,0x240500cb),
   (0x088d62a4,0x240200d3,0x240200cb),(0x088d62fc,0x240200d2,0x240200ca)]:
   word(a,old,new,'Native DAÑO crop, collision-free dm relocation and first-row clearance')
  # Item crown: both rarity variants in both narrow and wide item detail panes.
  # Reserve x=184..198 relative to the pane origin; divider begins near +205.
  for a,old,new in [(0x089103ec,0x00623021,0x26a600b8),
                    (0x08910460,0x00623021,0x26a600b8),
                    (0x08910c7c,0x00623021,0x262600b8),
                    (0x08910cf0,0x00623021,0x262600b8)]:
   word(a,old,new,'Rare/legendary crown anchored right within item-name panel')
  # Cap header name without abbreviation at 145px, only for the two verified
  # caller addresses. Other list rendering continues to use its original ABI.
  helper_va=0x08d47370;helper_off=0x38bff0
  helper,labels,table=make_item_helper(helper_va,e)
  assert len(helper)<=1864 and not any(e[helper_off:helper_off+len(helper)])
  e[helper_off:helper_off+len(helper)]=helper
  for a in (0x0890fa5c,0x0890fa8c,0x0890fc68,0x0890fce4,0x0890fd5c,0x0890fdd8):
   word(a,0x0e22a138,0x0c000000|(helper_va>>2&0x3ffffff),'Fit detail header only; reserve crown column')
  # Emit isolated changed spans rather than the whole EBOOT.
  diffs=[i for i,(a,b) in enumerate(zip(original_e,e)) if a!=b];i=0
  while i<len(diffs):
   j=i+1
   while j<len(diffs) and diffs[j]-diffs[j-1]<=16:j+=1
   lo,hi=diffs[i],diffs[j-1]+1;patch(eb+lo,bytes(e[lo:hi]));i=j
  def replace_db(b):
   rows=db_records(b);p=8;ed=[]
   for k,row in enumerate(rows):
    new=TOKEN.sub(lambda m:STAT[m[0]],row)
    assert len(new)==len(row)
    if row!=new:
     b[p:p+len(row)]=new;ed.append(k)
    p+=len(row)+2
   terms['InProgramTxtDB.dat']={'records':ed}
   return b
  manual=Path(sys.argv[2]);assert sha(manual.read_bytes())==MANUAL
  def damage(b):
   _,q,pal=decode(b,False);q=q.copy();old=q.copy()
   # DM original native cell 158,64,44,32. Relocate without changing a single index.
   assert not np.any(q[64:96,202:246]);q[64:96,202:246]=q[64:96,158:202].copy();q[64:96,158:202]=0
   im=np.array(Image.open(manual).convert('RGBA'));crop=im[67:94,98:198].astype(np.int32)
   # Remove only the stray antialiased lower border of unused earlier damage label.
   assert not np.any(q[68:94,98:198])
   diff=np.sum((crop[:,:,None,:]-pal[None,None,:,:].astype(np.int32))**2,axis=3)
   idx=np.argmin(diff,axis=2).astype(np.uint8)
   assert np.array_equal(idx==0,crop[:,:,3]==0)
   q[67:94,98:198]=idx
   assert np.array_equal(q[64:96,202:246],old[64:96,158:202]);assert np.array_equal(q[0:54],old[0:54]);assert np.array_equal(q[96:],old[96:])
   packed=b[:-q.size//2]+(q[:,::2]|(q[:,1::2]<<4)).tobytes()
   _,check,p2=decode(packed,False);assert np.array_equal(check,q) and np.array_equal(p2,pal)
   imout=Image.fromarray(pal[q]);imout.save(P/'qa_atlas_local.png')
   return packed
  def shade(b):
   # state2 is the actual panel atlas; strengthen its native semi-transparent
   # black shade from 116 to 180 only in the three colored header palettes.
   # No change to color-chain palettes, letter indices or exterior transparency.
   _,q,p=decode(b,True);q=q.copy();before=q.copy();out=bytearray(b)
   for i in range(3):
    off=16+i*64+2*4
    assert out[off:off+4]==bytes([0,0,0,116])
    out[off+3]=180
   # MV label cell: extend original opaque black backing to the end of the
   # label column, without overwriting any letter pixels or adjacent values.
   assert np.all(q[37:46,100:137]!=0)
   r=q[37:46,100:139];r[r==2]=1
   out[-q.size//2:]=sw(q,4)
   _,chk,_=decode(out,True);assert np.array_equal(chk,q)
   assert np.array_equal(before[:37],q[:37]) and np.array_equal(before[46:],q[46:])
   return bytes(out)
  for key,desc_end,next_file,targets in [
   ('START_JP.LZS',52920,516653056,('InProgramTxtDB.dat','HABIT.dat','charhelp.dat','mitem.dat','magic.dat')),
   ('START_VM_JP.LZS',53108,519602176,('darksun1.dat','darksun2.dat','judgment.dat','sys5.txp','state2.txp'))]:
   at,sz=files['/PSP_GAME/USRDIR/'+key];s=iso[at:at+sz];raw=dec(s);target=bytearray(raw);pos=16+32*struct.unpack_from('<I',raw)[0]
   changed=[]
   for name,b in start(raw):
    if name in targets:
     b2=replace_db(bytearray(b)) if name=='InProgramTxtDB.dat' else damage(b) if name=='sys5.txp' else shade(b) if name=='state2.txp' else replace_terms(name,b)
     assert len(b2)==len(b);assert b2!=b
     target[pos:pos+len(b)]=b2;changed.append(name)
    pos+=len(b)
   assert pos==len(raw) and set(changed)==set(targets)
   z=lzs_replay(s,bytes(target));assert dec(z)==target and len(z)<=next_file-at
   assert iso[desc_end:desc_end+8]==struct.pack('<I',sz)+struct.pack('>I',sz)
   patch(at,z);patch(desc_end,struct.pack('<I',len(z))+struct.pack('>I',len(z)))
   print(key,sz,len(z),flush=True)
  so,sl=files['/PSP_GAME/USRDIR/SCRIPTPACK.DAT']
  talk_changes,talk_qa=scriptpack_changes(iso[so:so+sl])
  assert len(talk_qa)==17 and sum(x['choices'] for x in talk_qa.values())>90
  for o,b in talk_changes:patch(so+o,b)
  report={'talk':talk_qa,'terms':terms,'layout':layout,'mips':instr,'status':'static test only; not release validated'}
  (P/'patches.json').write_text(json.dumps(patches));(P/'edits.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v.get('tokens',v.get('records')) for k,v in terms.items()}))
if __name__=='__main__':main()
