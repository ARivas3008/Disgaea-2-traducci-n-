#!/usr/bin/env python3
"""Regression checks from original/cumulative patch history; no assertions of gameplay coverage."""
import struct, json, mmap,sys,zipfile,hashlib,re
from pathlib import Path
from native_b import dec,start,nis,atlas,decode
from vcdiff import spans
from edits_d import parse
P=Path(__file__).resolve().parent
W=P.parent
EB,EL,BIAS=859052032,3745216,0x8803fac
H=lambda b:hashlib.sha256(b).hexdigest()
def read_range(delta,jp,off,n):
 out=bytearray();end=off+n
 for q,k,dp,sr in spans(delta):
  p=max(q,off);r=min(q+k,end)
  if p<r:out.extend(delta[dp+p-q:dp+r-q] if dp is not None else jp[sr+p-q:sr+r-q])
 assert len(out)==n;return bytes(out)
def arc(m,o,d):
 l=struct.unpack_from('<I',m,d)[0];assert l==struct.unpack_from('>I',m,d+4)[0]
 return dict(start(dec(m[o:o+l])))
def main():
 with open(sys.argv[1],'rb') as j,open(sys.argv[2],'rb') as a,open(sys.argv[3],'rb') as b,mmap.mmap(j.fileno(),0,access=mmap.ACCESS_READ) as jp,mmap.mmap(a.fileno(),0,access=mmap.ACCESS_READ) as c,mmap.mmap(b.fileno(),0,access=mmap.ACCESS_READ) as d:
  rep=json.loads((P/'report_d.json').read_text());assert H(d)==rep['output']['target_sha256'];assert len(c)==len(d)==862797824
  prev=0
  for r in sorted(rep['patches'],key=lambda r:r['offset']):
   o,n=r['offset'],r['length'];assert c[prev:o]==d[prev:o] and H(c[o:o+n])==r['before'] and H(d[o:o+n])==r['after'];prev=o+n
  assert c[prev:]==d[prev:]
  e=d[EB:EB+EL];ec=c[EB:EB+EL];edits=rep['edits'];expected={int(r['va'],16)-BIAS:int(r['after'],16) for r in edits['mips']}
  differences=[o for o in range(0,EL,4) if ec[o:o+4]!=e[o:o+4]];assert sorted(expected)==differences
  assert all(struct.unpack_from('<I',e,o)[0]==v for o,v in expected.items())
  # Replay earlier confirmed instructions; explicit supersessions in A09C/D are allowed.
  seen={};exceptions=[]
  for ver in ['a09b','a09c','a09d']:
   for r in json.loads((W/ver/'edits.json').read_text())['mips']:
    seen[int(r['va'],16)-BIAS]=(int(r['after'],16),ver)
  assert all(struct.unpack_from('<I',e,o)[0]==v for o,(v,k) in seen.items())
  q=zipfile.ZipFile(W.parent/'recovered/Disgaea 2 traducción/A08U_sources.zip')
  old=json.loads(q.read('report.json'));verified_u=0
  for addr,before,after,reason in old['changes']:
   o=int(addr,16);v=int(after,16);actual=struct.unpack_from('<I',e,o)[0]
   if actual!=v:
    assert o in seen and actual==seen[o][0],(addr,reason,hex(actual),hex(v))
    exceptions.append(dict(offset=addr,reason=reason,final=hex(actual),superseded=seen[o][1]))
   else:verified_u+=1
  # A08T 16-slot cache and all its logic unchanged (mapped separately).
  dt=(P/'Disgaea2_RC13D_P21_A08T_FULL_ISO_Experimental.xdelta').read_bytes()
  t=read_range(dt,jp,EB,EL);assert H(t)=='b1f06549a14c02d54c87450a23392aeb0d6b0c778bee25638e892c046108d2b3'
  o=0x38a880+0x1670;n=2120;assert e[o:o+n]==t[o:o+n]
  # Specific stable base changes A08P->A08Q for shop controls/confirmation.
  p=read_range((P/'Disgaea2_RC13D_P21_A08P_FULL_ISO_Experimental.xdelta').read_bytes(),jp,EB,EL)
  q=read_range((P/'Disgaea2_RC13D_P21_A08Q_FULL_ISO.xdelta').read_bytes(),jp,EB,EL)
  qwords=[o for o in range(0,0x17d000,4) if p[o:o+4]!=q[o:o+4]]
  prior_q=[dict(offset=hex(o),before=p[o:o+4].hex(),after=q[o:o+4].hex(),final=e[o:o+4].hex(),preserved=e[o:o+4]==q[o:o+4]) for o in qwords]
  # Distinguish original approved handler and later explicit changes of text bank/geometry.
  assert all(r['preserved'] or int(r['offset'],16) in seen or e[int(r['offset'],16):int(r['offset'],16)+4]==t[int(r['offset'],16):int(r['offset'],16)+4] for r in prior_q)
  s0=arc(c,511639552,52920);s1=arc(d,511639552,52920);v0=arc(c,518193152,53108);v1=arc(d,518193152,53108)
  assert list(s0)==list(s1) and list(v0)==list(v1)
  for old,new,changed in [(s0,s1,{'anm0000.dat','InProgramTxtDB.dat'}),(v0,v1,{'anm0002.dat','number.txp'})]:
   assert set(k for k in old if old[k]!=new[k])==changed;assert all(len(old[k])==len(new[k]) for k in old)
  db0=parse(s0['InProgramTxtDB.dat']);db1=parse(s1['InProgramTxtDB.dat'])
  assert len(db1)==1105 and db1[118].strip()==b'Salir' and db1[569]==b'Aprobaci\xf0Cn'
  assert {i for i,(x,y) in enumerate(zip(db0,db1)) if x!=y}=={r['id'] for r in edits['db']}
  assert all(b'Rendirse' not in rec for rec in db1)
  # Approved assets, glyphs, animation, PMF, audio: compare exact bytes.
  assets={}
  for k in ['fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp','sys2.txp','WISH2.dat']:
   assert s0[k]==s1[k];assets[k]=H(s1[k])
  for k in ['sys5.txp','item.txp','state2.txp','charmake.txp']:
   assert v0[k]==v1[k];assets[k]=H(v1[k])
  # Every movie same bytes as A09C.
  inv=json.load(open(W/'inventory.json'))['jp'];movies=[]
  for k,(o,n,di) in inv.items():
   if k.lower().endswith('.pmf'):
    a0=struct.unpack_from('<I',c,di)[0];a1=struct.unpack_from('<I',d,di)[0];assert a0==a1 and c[o:o+a0]==d[o:o+a1]
    movies.append(dict(name=k,bytes=a1,sha256=H(d[o:o+a1])))
  assert len(movies)==9
  movie0=next(x for x in movies if x['name'].endswith('MOV00.PMF'));assert movie0['sha256']=='0ef9e5773d5a102cee7753216af654de7b88f22798b083940d0243832b050b93'
  # External container directory, all member lengths, and non-authorized files.
  an0=dict(nis(c[579371008:579371008+68324111]));an1=dict(nis(d[579371008:579371008+68324111]))
  assert list(an0)==list(an1) and all(len(an0[k])==len(an1[k]) for k in an0)
  external=[k for k in an0 if an0[k]!=an1[k]]
  for k in external:
   assert k.endswith('.dat')
  du=json.loads((P/'duplicate_audit.json').read_text());assert not du['candidates']
  menu=json.loads((P/'menu_audit.json').read_text());assert menu['count']==271 and not menu['candidates']
  out=dict(iso_sha=H(d),unchanged_outside_authorized_intervals=True,intervals=len(rep['patches']),db_records=len(db1),db_changes=len(edits['db']),mips_changes=len(expected),prior_mips_BCD=len(seen),prior_U_preserved=verified_u,prior_U_superseded=exceptions,prior_Q=prior_q,cache_bytes_identical=2120,cache_16_slots_preserved=True,approved_assets=assets,external_members=len(an0),external_changed=external,affected_visual_planes=len(edits['visual']),pmf=movies,duplicate_planes=du['planes'],duplicate_candidates_remaining=0,menu_consumers=menu['count'],menu_width_candidates=0,render_font='exact',performance_physical_device='not tested')
  (P/'qa_d.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=='__main__':main()
