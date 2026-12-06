#!/usr/bin/env python3
"""Reproducible source-only bulk Spanish narrative diagnostic. Original Japanese ISO/ELF required.
Every key is audited; rejected alignments and absent DLC remain pending. Not a release installer.
"""
import argparse,collections,hashlib,json,pathlib,shutil,struct,subprocess,sys,tempfile
P=pathlib.Path;HERE=P(__file__).resolve().parent;RH=HERE.parent
sys.path[:0]=[str(RH/x) for x in ('v94_rc07','v94_rc05','v94_rc04')]
import narrative_plan as np
import bank_engine as be
import persistent_layout as pl
import reconstruct_diagnostic as font
import compact_event101 as compact
import build_native_stride112 as native
need=np.need;sha=np.sha

def file_sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read_talk(t):
 n,base,offs,rs=compact.read_talk(t)
 return [(struct.unpack_from('<I',t,8+32*i+4)[0],offs[i],r) for i,r in enumerate(rs)]
def replace(old,spans,bank):
 parts=[];rev=[];cursor=0;delta=0
 for a,b,pages in spans:
  need(cursor<=a<b<=len(old),'Span bounds');payload=bank.payload(pages);parts.extend([old[cursor:a],payload]);rev.append((a+delta,old[a:b],payload));delta+=len(payload)-(b-a);cursor=b
 parts.append(old[cursor:]);new=b''.join(parts);restored=new
 for pos,orig,payload in reversed(rev):
  need(restored[pos:pos+len(payload)]==payload,'Reverse span mismatch');restored=restored[:pos]+orig+restored[pos+len(payload):]
 need(restored==old,'Nontext change');return new

def build(iso,elf_file,out,qa_path,cxx='g++'):
 need(not out.exists() and not qa_path.exists() and len({iso.resolve(),elf_file.resolve(),out.resolve(),qa_path.resolve()})==4,'Use distinct new outputs')
 need(file_sha(iso)==native.ORIGINAL_ISO,'Wrong original ISO');original_elf=elf_file.read_bytes();need(sha(original_elf)==native.ORIGINAL_ELF,'Wrong decrypted original EBOOT')
 with iso.open('rb') as f:f.seek(508264448);pack=f.read(3362798);f.seek(511639552);start=f.read(5012594)
 need(sha(pack)==compact.SOURCE_PACK and sha(start)=='16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18','Original resource mismatch')
 res,_,_=font.font(start);raw=font.gf.lzs(start);ix=font.member_ranges(raw);a=bytearray(raw)
 for n,b in res.items():lo,hi=ix[n];need(hi-lo==len(b),'Font resource length');a[lo:hi]=b
 fixed=bytes(a);need(sha(fixed)=='2a28bec4aa43af44355e6f1a29c713dd85f3009893e2cae3d0f50778b22b3657','Corrected font mismatch')
 need(b'\x01'+be.MARKER not in pack and b'\x01'+be.MARKER not in fixed,'Native bank marker collision')
 advance,encode=pl.font_codec(res['fontB.fnt'],res['fontB.ftd']);bank=be.Bank(advance,encode)
 lo,hi=ix['talk00.dat'];members={'talk00.dat':fixed[lo:hi]};headers={}
 for h in range(16,16+44*struct.unpack_from('<I',pack,12)[0],44):
  n=pack[h:h+32].split(b'\0')[0].decode();o,z=struct.unpack_from('<II',pack,h+32)
  if n.startswith('talk'):members[n]=pack[o:o+z];headers[n]=(h,o,z)
 original={n:read_talk(t) for n,t in members.items()};copies=collections.defaultdict(list)
 for n,rs in original.items():
  for i,(ev,o,b) in enumerate(rs):copies[ev,b].append((n,i))
 master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB);plans,ledger=np.make(master,original,pl.paginate,advance,encode);lmap={tuple(r['key']):r for r in ledger}
 # Reject any native body with competing Spanish spans; identical variants can be applied atomically.
 candidates=collections.defaultdict(list);changes=collections.defaultdict(dict)
 for r in plans:
  s,ev,n,i,o=r['key'];ev0,off,old=original[n][int(i)];need(sha(old)==r['original_sha256'],'Record hash');new=replace(old,r['spans'],bank);candidates[ev0,old].append((r,new))
 room={n:len(t) for n,t in members.items()};admitted=[]
 # Admit shrinkers first; no aliasing needed and all original member extents remain bounded.
 for (ev,old),rs in sorted(candidates.items(),key=lambda x:min(len(v)-len(x[0][1]) for _,v in x[1])):
  variants={new for r,new in rs};keys=[tuple(r['key']) for r,new in rs]
  if len(variants)!=1:
   for k in keys:lmap[k].update(status='blocked',reason='Conflicting editorial variants of identical native body')
   continue
  new=next(iter(variants));cp=copies[ev,old];d=len(new)-len(old);counts=collections.Counter(n for n,i in cp)
  if any(room[n]+d*k>len(members[n]) for n,k in counts.items()):
   for k in keys:lmap[k].update(status='blocked',reason='Original member capacity')
   continue
  for n,i in cp:need(i not in changes[n],'Physical record conflict');changes[n][i]=new
  for n,k in counts.items():room[n]+=d*k
  for k in keys:lmap[k].update(status='inserted_static',reason=None,physical_copies=len(cp),record_sha256=sha(new))
  admitted.append((ev,old))
 # Ensure every previously integrated RC07 master key remains integrated.
 prior=json.loads((RH/'v94_rc07/NARRATIVE_INTEGRATION_INVENTORY.json').read_text())['entries'];oldkeys={(r['section'],r['event'],r['resource'],r['record'],r['offset']) for r in prior if r['rc07_state'].startswith('inserted')}
 need(len(oldkeys)==21 and all(lmap[k]['status']=='inserted_static' for k in oldkeys),'Regression of previously integrated RC07 keys')
 outpack=bytearray(pack);mqa=[];newtalks={}
 for n,ch in changes.items():
  if not ch:continue
  t=members[n];nt=compact.fixed_member(t,ch,[],len(t));need(len(nt)==room[n],'Member size calculation');newtalks[n]=nt
  if n!='talk00.dat':h,o,z=headers[n];struct.pack_into('<I',outpack,h+36,len(nt));outpack[o:o+z]=nt+bytes(z-len(nt))
  mqa.append({'resource':n,'modified_records':len(ch),'original_bytes':len(t),'new_bytes':len(nt),'sha256':sha(nt)})
 need(len(outpack)==len(pack),'SCRIPTPACK changed total size')
 # Reconstruct inner START directory, preserving all other member bytes; original member ordering remains exact.
 head=bytearray(fixed[:min(v[0] for v in ix.values())]);body=bytearray()
 for i,(n,(lo,hi)) in enumerate(ix.items()):
  body.extend(newtalks.get(n,fixed[lo:hi]));struct.pack_into('<I',head,16+32*i,len(body))
 newstart=bytes(head+body);ix2=font.member_ranges(newstart);need(list(ix)==list(ix2),'START member order')
 for n,(lo,hi) in ix.items():a,b=ix2[n];need(newstart[a:b]==newtalks.get(n,fixed[lo:hi]),'START member verification')
 with tempfile.TemporaryDirectory() as tmp:
  exe=P(tmp)/'compress';subprocess.run([cxx,'-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
  marker=struct.unpack_from('<I',start,12)[0];tokens=subprocess.run([str(exe),str(marker)],input=newstart,stdout=subprocess.PIPE,check=True).stdout
 cs=b'dat\0'+struct.pack('<III',len(newstart),len(tokens)+12,marker)+tokens
 need(len(cs)<=len(start) and font.gf.lzs(cs)==newstart,'START compressed extent/roundtrip')
 elf,bqa=bank.elf(native.stride112(native.native(original_elf)))
 # Large bank ELF gets its own aligned disc extent. Keep every original SCRIPTPACK member start.
 oldsize=iso.stat().st_size;new_offset=(oldsize+32767)&~32767;end=(new_offset+len(elf)+32767)&~32767
 try:
  with iso.open('rb') as src,out.open('xb') as dst:shutil.copyfileobj(src,dst,4*1024*1024)
  with out.open('r+b') as f:
   f.seek(new_offset);f.write(elf);f.write(bytes(end-new_offset-len(elf)));f.seek(49304+2);f.write(struct.pack('<I',new_offset//2048)+struct.pack('>I',new_offset//2048)+struct.pack('<I',len(elf))+struct.pack('>I',len(elf)))
   f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048));f.seek(508264448);f.write(outpack);f.seek(511639552);f.write(cs);f.write(bytes(len(start)-len(cs)));f.seek(52910+10);f.write(struct.pack('<I',len(cs))+struct.pack('>I',len(cs)))
   f.seek(new_offset);need(f.read(len(elf))==elf,'ELF readback');f.seek(508264448);need(f.read(len(pack))==outpack,'Pack readback');f.seek(511639552);need(f.read(len(cs))==cs,'START readback')
 except BaseException:out.unlink(missing_ok=True);raise
 counts=collections.Counter(r['status'] for r in ledger);result={'version':'V94-CANONICAL bulk diagnostic','source_master':np.MASTER_BLOB,'source_iso':native.ORIGINAL_ISO,'iso_sha256':file_sha(out),'iso_bytes':out.stat().st_size,'pack_sha256':sha(outpack),'start_sha256':sha(cs),'start_decoded_sha256':sha(newstart),'elf_sha256':sha(elf),'elf_bytes':len(elf),'elf_lba':new_offset//2048,'narrative_counts':dict(counts),'prior_keys_preserved':len(oldkeys),'physical_records':sum(map(len,changes.values())),'blocked_reasons':dict(collections.Counter(r['reason'] for r in ledger if r['status']=='blocked')),'members':mqa,**bqa,'ledger':ledger,'release_allowed':False}
 with qa_path.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2)
 return {k:v for k,v in result.items() if k not in ('ledger','members')}
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for n in ('iso','decrypted_eboot','output','report'):ap.add_argument(n,type=P)
 ap.add_argument('--diagnostic',action='store_true',required=True);ap.add_argument('--cxx',default='g++');a=ap.parse_args();print(json.dumps(build(a.iso,a.decrypted_eboot,a.output,a.report,a.cxx),indent=2,ensure_ascii=False))
if __name__=='__main__':main()
