#!/usr/bin/env python3
"""Integrate and read back the five edited graphics/metadata assets and QA DLCs."""
from fix_narrative import *
import collections
from pathlib import Path
P=Path
O=P('A09J.iso');shutil.copyfile('A09J_text.iso',O)
with open('A09J_text.iso','rb') as fi,mmap.mmap(fi.fileno(),0,access=mmap.ACCESS_READ) as old:
 t=tree(old);dp=dir_positions(old)
 mapping={}
 for n,f in [('ICON0.PNG','ICON0_ES.PNG'),('PIC0.PNG','PIC0_ES.PNG'),('PARAM.SFO','PARAM_ES.SFO'),('ICON1.PMF','ICON1_ES.PMF'),('MOV00.PMF','MOV00_ES.PMF')]:
  k,= [k for k in t if k.endswith('/'+n) and '/UPDATE/' not in k]
  mapping[k]=P(f).read_bytes()
 with O.open('r+b') as fo:
  for k,b in mapping.items():
   o,z=t[k];end=min([x for x,s in t.values() if x>o]+[len(old)])
   assert len(b)<=end-o,(k,len(b),end-o)
   fo.seek(o);fo.write(b);fo.write(bytes(max(0,z-len(b))))
   fo.seek(dp[k]+10);fo.write(struct.pack('<I',len(b))+struct.pack('>I',len(b)))
 with O.open('rb') as of,mmap.mmap(of.fileno(),0,access=mmap.ACCESS_READ) as m:
  nt=tree(m);assert set(nt)==set(t)
  dif=[]
  for k,(o,z) in nt.items():
   oo,zz=t[k];b=m[o:o+z];ob=old[oo:oo+zz]
   assert b==mapping.get(k,ob),k
   if b!=ob:dif.append(dict(path=k,before=sha(ob),after=sha(b)))
  e=m[nt['/PSP_GAME/SYSDIR/EBOOT.BIN'][0]:sum(nt['/PSP_GAME/SYSDIR/EBOOT.BIN'])]
  base=(struct.unpack_from('<I',e,BASE)[0]&65535)*65536+(struct.unpack_from('<I',e,BASE+4)[0]&65535);count=struct.unpack_from('<I',e,COUNT)[0]&65535
  bank=[e[base+i*128:base+(i+1)*128] for i in range(count)]
  assert len(bank)==10640 and all(r[:3]==b'\x01\x7f\x1d' for r in bank)
  iso_sha=sha(m)
 qa=json.loads(P('QA_NARRATIVE.json').read_text())
 dz=zipfile.ZipFile(next(P('inputs').rglob('*.zip')));refs=0;checked=[];seen={}
 for q in qa['dlc']:
  n=q['file'];ob=dz.read(n);nb=(P('private_dlc')/n).read_bytes();assert sha(ob)==q['before'] and sha(nb)==q['after']
  if q['before'] in seen:
   assert q['after']==seen[q['before']];checked.append(n);continue
  seen[q['before']]=q['after'];oo=dict(nis(ob));nn=dict(nis(nb));assert set(oo)==set(nn)
  assert all(oo[k]==nn[k] for k in oo if k!='start_jp.lzs')
  os=dict(start(dec(oo['start_jp.lzs'])));ns=dict(start(dec(nn['start_jp.lzs'])));assert set(os)==set(ns)
  assert all(os[k]==ns[k] for k in os if k!='talk00.dat')
  a=recs(os['talk00.dat']);b=recs(ns['talk00.dat']);assert len(a)==len(b)
  for i,((ev,off,s),(ev2,off2,t)) in enumerate(zip(a,b)):
   assert ev==ev2
   assert (s==t)==(i!=1245),(n,i)
   if i==1245:assert parts(s)[::2]==parts(t)[::2] and ev==3014011
   for match in re.finditer(rb'\x01\x7f\x1a([\x20-\x7e]{3})\x00',t):
    ix=sum((v-32)*95**(2-j) for j,v in enumerate(match[1]));assert ix<len(bank) and bank[ix][:3]==b'\x01\x7f\x1d';refs+=1
  checked.append(n)
 if 'PARAM.PBP' in dz.namelist():assert dz.read('PARAM.PBP')==(P('private_dlc')/'PARAM.PBP').read_bytes()
 assert len(checked)==18 and len(seen)==5
 report=dict(iso_sha=iso_sha,graphics=dif,unchanged_other_iso_members=True,pmf=[json.loads(P(f'{n}_report.json').read_text()) for n in ['MOV00','ICON1']],narrative=qa['records'],dlc_files=checked,dlc_variants=len(seen),dlc_refs_verified_unique=refs,dlc_other_members_and_records_identical=True,param_pbp_unchanged=True,static_only=True)
 P('QA_FINAL.json').write_text(json.dumps(report,indent=2));print('PASS',iso_sha,'DLC bank refs',refs,flush=True)
