#!/usr/bin/env python3
"""A09H: eliminate incompatible LZS backrefs & relocate overlapping text cache.
All changes authenticated against the exact A09G ISO. Preserve fit routines.
"""
import sys,struct,hashlib,json,mmap,re
from pathlib import Path
from strict_lzs import repair,decode_lzs
from audit_regressions import iso_files, db_records
from talkfix import enc
from native_b import nis,start
P=Path(__file__).resolve().parent
BASE='d0346e8083fb17c52ef7369f9db8738d12ed41f1b10593cf4c583b70cbc0125c'

def main(path):
 report={'base_sha256':BASE,'elf':{},'lzs':{},'guide':{},'terminology':{}}
 patches=[]
 def patch(o,b):
  name=f'patch_{o}.bin';(P/name).write_bytes(b);patches.append((o,name))
 with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  assert hashlib.sha256(m).hexdigest()==BASE
  fs=iso_files(m);eo,el=fs['/PSP_GAME/SYSDIR/EBOOT.BIN'];source=m[eo:eo+el];e=bytearray(source);ph=struct.unpack_from('<I',e,28)[0]
  pt=struct.unpack_from('<8I',e,ph+3*32);assert pt[0]==1 and pt[2]==0x8d45c00 and pt[4]==pt[5]==0x2104
  # Isolate the whole executable fitting helper, including its predecessor's
  # delay slot, from the original writable range. Maintain four PT_LOADs.
  fit_lo,fit_hi=0x8d47370,0x8d475dc
  old_counter,old_slots=0x8d47374,0x8d47378
  fit_va=(pt[2]+pt[4]+15)&~15;fit_off=pt[1]+fit_va-pt[2]
  assert fit_va==0x8d47d10 and fit_off==ph
  new_ph=(fit_off+fit_hi-fit_lo+15)&~15
  head=bytearray(source[ph:ph+128])
  assert not any(source[ph+128:new_ph+128])
  def pos(va):return pt[1]+va-pt[2]
  helper=bytearray(source[pos(fit_lo):pos(fit_hi)])
  move=fit_va-fit_lo;redirects=[]
  # Update native J/JAL references, not arbitrary constants or table data.
  for i in range(4):
   phdr=struct.unpack_from('<8I',head,32*i)
   for off in range(phdr[1],phdr[1]+phdr[4],4):
    w=struct.unpack_from('<I',source,off)[0]
    target=(w&0x3ffffff)<<2
    if w>>26 not in (2,3) or not fit_lo<=target<fit_hi:continue
    va=phdr[2]+off-phdr[1]
    new=(w&0xfc000000)|((target+move)>>2)
    if fit_lo<=va<fit_hi:struct.pack_into('<I',helper,va-fit_lo,new)
    else:struct.pack_into('<I',e,off,new)
    redirects.append({'va':hex(va),'old_target':hex(target),'new_target':hex(target+move)})
  assert len(redirects)==23
  e[pos(fit_lo):pos(fit_hi)]=b'\0'*(fit_hi-fit_lo)
  # Leave the width LUT at its original address; code uses its original absolute pointer.
  e[ph:new_ph+128]=b'\0'*(new_ph+128-ph)
  e[fit_off:fit_off+len(helper)]=helper
  filesz=fit_off+len(helper)-pt[1];new_counter=(pt[2]+filesz+15)&~15;new_slots=new_counter+4;end=new_slots+16*116
  assert new_counter==0x8d47f80 and end==0x8d486c4
  def word(va,b,a):
   o=pos(va);assert struct.unpack_from('<I',e,o)[0]==b,(hex(va),hex(b));struct.pack_into('<I',e,o,a)
   return {'va':hex(va),'old':hex(b),'new':hex(a)}
  words=[word(0x8d4729c,0x25087378,0x25080000|new_slots&65535),word(0x8d47308,0x25087374,0x25080000|new_counter&65535),word(0x8d47334,0x25087378,0x25080000|new_slots&65535)]
  struct.pack_into('<II',head,96+16,filesz,end-pt[2])
  e[new_ph:new_ph+128]=head;struct.pack_into('<I',e,28,new_ph)
  report['elf']={'old_cache':[hex(old_counter),hex(old_slots+16*116)],'new_cache':[hex(new_counter),hex(end)],'slot_count':16,'slot_size':116,'segment_filesz':hex(filesz),'segment_memsz':hex(end-pt[2]),'changes':words,'reported_return_address':'0x08911640','old_fit_code':[hex(fit_lo),hex(fit_hi)],'new_fit_code':[hex(fit_va),hex(fit_va+len(helper))],'redirected_jumps':redirects,'fit_routines_preserved':True}
  # Standardize the eight bank lines matching the already-localized option.
  # Keep fixed 128-byte slot lengths and control bytes; no event offsets change.
  for mt in list(re.finditer(b'Extra Gain',source)):
   off=mt.start()//128*128;slot=source[off:off+128];a=slot.index(0);raw=slot[:a];assert b'Extra Gain' in raw and not any(slot[a:]);new=raw.replace(b'Extra Gain',b'Aprendizaje extra');assert len(new)<128
   e[off:off+128]=new.ljust(128,b'\0')
   report['terminology'][hex(off)]='Extra Gain -> Aprendizaje extra'
  assert len(report['terminology'])==8
  # Optional precisely identified native placard edits, if validated separately.
  if (P/'banner.json').exists():
   banner=json.loads((P/'banner.json').read_text());mods=[]
   for item in banner['words']:
    va,old,new=(int(item[k],16) for k in ('va','before','after'));pos=va-0x8803fac
    assert struct.unpack_from('<I',e,pos)[0]==old;struct.pack_into('<I',e,pos,new);mods.append(item)
   report['banner']=banner
  # Every byte modified in EBOOT proven to match expected old value and fixed slot size.
  diff=[i for i,(a,b) in enumerate(zip(source,e)) if a!=b];p=0
  while p<len(diff):
   q=p+1
   while q<len(diff) and diff[q]-diff[q-1]<=16:q+=1
   a=diff[p];z=diff[q-1]+1;patch(eo+a,e[a:z]);p=q
  (P/'h.elf').write_bytes(e)
  for name,(o,z) in fs.items():
   if not name.endswith('.LZS'):continue
   s=m[o:o+z];new,count=repair(s);nextfile=min(x for x,y in fs.values() if x>o)
   assert len(new)<=nextfile-o
   raw,_=decode_lzs(s);raw2,bad=decode_lzs(new,strict=True);assert raw2==raw and bad==0
   report['lzs'][name.rsplit('/',1)[-1]]={'before_bytes':z,'after_bytes':len(new),'fixed_overlapping_tokens':count,'decoded_sha256':hashlib.sha256(raw).hexdigest(),'native_nonoverlap':True}
   if new==s:continue
   # Authenticate directory-record extent and both endian size fields.
   at=None
   for pos in range(16*2048,64*2048):
    if m[pos:pos+16]==struct.pack('<I',o//2048)+struct.pack('>I',o//2048)+struct.pack('<I',z)+struct.pack('>I',z):
     assert at is None;at=pos+8
   assert at is not None
   patch(o,new);patch(at,struct.pack('<I',len(new))+struct.pack('>I',len(new)))
  # Native choice buffers use 56-byte slots: 2-byte bullet + glyphs + NUL.
  # The full F0 form has 59 bytes; the last s and terminator were overwritten
  # by the next bullet. Keep the full label with ASCII for the last word.
  at,n=fs['/PSP_GAME/USRDIR/SCRIPTPACK.DAT'];sp=m[at:at+n]
  full=enc('Aprender técnicas especiales');old=enc('Aprender técnicas espec.')
  new=enc('Aprender técnicas ')+b'especiales'
  assert len(full)+3==59 and len(new)+3==49
  desc=[]
  for i in range(struct.unpack_from('<I',sp,12)[0]):
   t=16+i*44;name=sp[t:t+32].split(b'\0')[0].decode();o,z=struct.unpack_from('<II',sp,t+32);desc.append((t,name,o,z))
  all_choices=0;total=0
  for t,name,o,z in desc:
   if not name.startswith('talk'):continue
   b=sp[o:o+z]
   matches=list(re.finditer(rb'\x14\x01\x81\x45([^\x00]*)\x00',b));all_choices+=len(matches)
   oversized=[q[1] for q in matches if len(q[1])+3>56]
   assert all(q==full for q in oversized)
   if not oversized:continue
   count,dup=struct.unpack_from('<II',b);assert count==dup;headsize=8+count*32
   offsets=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(count)]+[len(b)-headsize]
   head=bytearray(b[:headsize]);data=bytearray()
   for i,(a,zz) in enumerate(zip(offsets,offsets[1:])):
    raw=b[headsize+a:headsize+zz];struct.pack_into('<I',head,8+i*32,len(data))
    data+=raw.replace(b'\x14\x01\x81\x45'+full+b'\0',b'\x14\x01\x81\x45'+new+b'\0')
   result=bytes(head+data);assert result.count(new)==len(oversized) and not result.count(full) and not result.count(old)
   assert all(len(q[1])+3<=56 for q in re.finditer(rb'\x14\x01\x81\x45([^\x00]*)\x00',result))
   assert all(result[12+i*32:40+i*32]==b[12+i*32:40+i*32] for i in range(count))
   assert len(result)<z
   patch(at+t+36,struct.pack('<I',len(result)));patch(at+o,result)
   report['guide'][name]={'full':len(oversized),'abbreviated':0,'slot_bytes':56,'old_bytes':59,'new_bytes':49}
   total+=len(oversized)
  assert total==120 and len(report['guide'])==17 and all_choices==2871
  report['guide_audit']={'choices':all_choices,'oversize_before':total,'oversize_after':0}
 (P/'patches.json').write_text(json.dumps(patches));(P/'edits.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main(sys.argv[1])
