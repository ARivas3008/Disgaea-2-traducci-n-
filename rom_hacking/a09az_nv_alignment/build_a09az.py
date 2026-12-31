#!/usr/bin/env python3
"""A09AZ: align every verified NV list column to its stationary header."""
import json,mmap,pathlib,shutil,struct,sys,hashlib
W=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(W/'a09ay'));sys.path.insert(0,str(W))
from build_a09ay import w,sha,offset,read,elf_segments,add,j,jal
from compose import compose
from iso9660 import iso_files
from vcdiff import windows
P=W/'a09az'
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
AY='cc0ebc52bf71ec44e3c41d2d4a72828b07d06471a2f45c38101ae28ab7d44c4e'
DELTA='ac75e18c6ba11f487125942f6c4fa1d19c41724889628b43a30102bb311c9b8f'
PARTY=0x08d4b254; NARROW=PARTY+12; NATIVE=0x089158dc; OLD=0x08853204
def main():
 parent=W/'A09AY.iso';dest=W/'A09AZ.iso'
 d=(W/'out/Disgaea2_RC13D_P21_A09AY_FULL_ISO_Experimental.xdelta').read_bytes()
 assert sha(d)==DELTA
 with (W/'JP.iso').open('rb') as jf,parent.open('rb') as of,mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ) as jp,mmap.mmap(of.fileno(),0,access=mmap.ACCESS_READ) as old:
  assert sha(jp)==JP and sha(old)==AY
  files=iso_files(old);ep,el=files['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=old[ep:ep+el]
  # Both callers of 08907c60 have 16px NV header (175 or 339).
  # Both use the same row-relative start x=header left; unit origin=left+8.
  # A09AY wrapper's 40 bytes now contain two independent tail calls.
  assert read(e,PARTY,40)==w(0x8faa003c,0x3c0b0895,0x356b20cc,0x154b0004,0,0x24840018,j(NATIVE),0x240a0008,j(OLD),0)
  replacement=w(add(4,4,8),j(NATIVE),add(10,0,8),add(4,4,6),j(NATIVE),add(10,0,8),0,0,0,0)
  changes=[(offset(e,PARTY),replacement)]
  # 14px headers in the senator and four-row character selector.
  calls=[0x0890e65c,0x08937e84,0x08937ea8,0x08937ecc]
  for a in calls:
   assert read(e,a,4)==w(jal(OLD));changes.append((offset(e,a),w(jal(NARROW))))
  # Exhaustive audit of the eight native left-aligned calls: the other
  # four are standalone equipment/item level or PV, never NV list columns.
  pat=w(jal(OLD));sites=[]
  for _,(t,o,v,p,fs,ms,fl,al) in elf_segments(e):
   if t==1 and fl&1:sites += [v+i-o for i in range(o,o+fs-3,4) if e[i:i+4]==pat]
  assert set(sites)==set(calls+[0x089112f4,0x089113b4,0x0894a93c,0x08952114])
  # Inventory of explicit atlas UV for NV headings: 4 list headers + 2
  # stand-alone card icons. Headers themselves are byte identical.
  headings=[]
  for _,(t,o,v,p,fs,ms,fl,al) in elf_segments(e):
   if t!=1 or not fl&1:continue
   for pos in range(o+112,o+fs-3,4):
    if e[pos:pos+4]!=w(0x0e20ccf6):continue
    before=struct.unpack('<28I',e[pos-112:pos])
    if all(x in before for x in (0x24020024,0x2402001c,0x2402000c)):headings.append(v+pos-o)
  assert set(headings)=={0x0890e4d0,0x089112d4,0x08911394,0x08937d38,0x0894a85c,0x08952020}
  x=bytearray(e)
  for pos,b in changes:x[pos:pos+len(b)]=b
  for h in headings:assert read(x,h-72,80)==read(e,h-72,80)
  # Preserve all previous pair routines, name fitting, and header positions.
  assert read(x,0x08d4b10c,PARTY-0x08d4b10c)==read(e,0x08d4b10c,PARTY-0x08d4b10c)
  (W/'EBOOT_AZ.BIN').write_bytes(x)
  patches=[(ep+p,b) for p,b in changes]
  out=compose(d,patches)
  shutil.copyfile(parent,dest)
  with dest.open('r+b') as f:
   for p,b in patches:f.seek(p);f.write(b)
  with dest.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as new:
   assert iso_files(new)==files
   cur=0
   for p,b in sorted(patches):assert old[cur:p]==new[cur:p];cur=p+len(b)
   assert old[cur:]==new[cur:]
   pos=0;h=hashlib.sha256()
   for win in windows(out):
    for t,n,o,s in win:
     assert t==pos;v=out[o:o+n] if o is not None else jp[s:s+n];assert v==new[t:t+n];h.update(v);pos+=n
   assert pos==len(new) and sha(new)==h.hexdigest()
   p=W/'out/Disgaea2_RC13D_P21_A09AZ_FULL_ISO_Experimental.xdelta';p.write_bytes(out)
   qa={'version':'A09AZ','source_sha256':JP,'parent_iso_sha256':AY,'parent_patch_sha256':DELTA,'iso_sha256':h.hexdigest(),'patch_sha256':sha(out),'patch_bytes':len(out),'full_target_verified':True,'only_iso_member_changed':'/PSP_GAME/SYSDIR/EBOOT.BIN','DLC_unchanged':True,'media_and_editorial_unchanged':True,'names_and_headings_unchanged':True,'party_wrapper':hex(PARTY),'narrow_wrapper':hex(NARROW),'changed_ranges':[(hex(p),len(b)) for p,b in changes],'atlas_nv_header_calls':[hex(h) for h in headings],'left_number_calls_audited':[hex(h) for h in sites],'alignment_profiles':{'party':{'header':[175,191],'units':[183,191]},'shared_second':{'header':[339,355],'units':[347,355]},'senators':{'header':[277,291],'units':[283,291]},'four_row_selector':{'header_relative':[156,170],'units_relative':[162,170]}},'user_accepts_name_overlap':True}
   (P/'A09AZ_STATIC_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2))
if __name__=='__main__':main()
