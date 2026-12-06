#!/usr/bin/env python3
"""RC08: extend pinned 910-block staging ISO with native glyph aliases and optional DLC.
Preserves all prior physical record bodies and bank IDs. Produces diagnostic outputs only.
"""
import argparse,collections,copy,hashlib,json,pathlib,struct,subprocess,sys,tempfile,shutil
P=pathlib.Path;HERE=P(__file__).resolve().parent
RH=HERE.parent if (HERE.parent/'v94_canonical').is_dir() else P('/mnt/data/canonical_work/repo/rom_hacking')
sys.path[:0]=[str(RH/'v94_canonical'),str(RH/'start_jp'),str(RH/'v93_s01')]
import build_mass_narrative as m
import bank_engine as be
import start_jp_tool as st
import apply_system as ds
need=m.need;sha=m.sha
ALIASES={'【':0xbc,'】':0xbd,'♪':0xbe}
BASE_HASH='5f7e536aede17171c2c72bf58977ca5619432c3075fd3bb2921c66329b88e643'

def read(p,o,n):
 with p.open('rb') as f:f.seek(o);return f.read(n)
def font_extra(res):
 f,d=bytearray(res['fontB.fnt']),bytearray(res['fontB.ftd']);advance,encode=m.pl.font_codec(bytes(f),bytes(d));width={}
 for c,t in ALIASES.items():
  a,b=c.encode('cp932');j=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40;i=0x2360+t
  g,k=struct.unpack_from('<H',f,2*j)[0],struct.unpack_from('<H',d,2*j)[0]
  need(g and k>>8<15 and not struct.unpack_from('<H',f,2*i)[0] and not struct.unpack_from('<H',d,2*i)[0],'Alias slot/metric')
  struct.pack_into('<H',f,2*i,g);struct.pack_into('<H',d,2*i,k);width[c]=15-(k>>8)
 new={**res,'fontB.fnt':bytes(f),'fontB.ftd':bytes(d)}
 return new,lambda c:width[c] if c in width else advance(c),lambda s:b''.join(bytes((0xf0,ALIASES[c])) if c in ALIASES else encode(c) for c in s)
def bank_from_elf(elf,advance,encode,n):
 bank=be.Bank(advance,encode);ph=struct.unpack_from('<I',elf,28)[0];_,fo,va,*_=struct.unpack_from('<8I',elf,ph+32);off=lambda x:fo+x-va
 inverse={}
 for c in 'áéíóúÁÉÍÓÚñÑüÜäàìùāō¡¿«»º—·–':inverse[encode(c)[1]]=c
 for i in range(n):
  a,b=struct.unpack_from('<II',elf,off(0x08d3fca0)+8*i);raw=elf[off(a):off(b)];s='';k=0
  while k<len(raw):
   if raw[k]==0xf0:s+=inverse[raw[k+1]];k+=2
   else:s+=chr(raw[k]);k+=1
  need(bank.raw(s)[3:-1]==raw and s not in bank.ids,'Bank row exactness');bank.ids[s]=i;bank.rows.append(s)
 return bank

def build(original,staging,oldqa,dlc,out,report):
 need(m.file_sha(original)==m.native.ORIGINAL_ISO and m.file_sha(staging)==BASE_HASH,'Source ISO mismatch')
 need(not out.exists() and not report.exists(),'New outputs only');out.mkdir()
 q=json.loads(oldqa.read_text());need(q['iso_sha256']==BASE_HASH and q['narrative_counts']=={'inserted_static':910,'blocked':794},'Prior QA')
 oldpack=read(original,508264448,3362798);pack=read(staging,508264448,3362798);os=read(original,511639552,5012594);ss=read(staging,511639552,struct.unpack('<I',read(staging,52920,4))[0]);oraw=st.decode(os);sraw=st.decode(ss);origassets=st.assets(oraw);assets=st.assets(sraw)
 need(sha(pack)==q['pack_sha256'] and sha(sraw)==q['start_decoded_sha256'],'Staging resources')
 res={k:assets[k] for k in ['fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp']};res,advance,encode=font_extra(res)
 lba=struct.unpack('<I',read(staging,49306,4))[0];elf=read(staging,lba*2048,struct.unpack('<I',read(staging,49314,4))[0]);need(sha(elf)==q['elf_sha256'],'Staging ELF')
 bank=bank_from_elf(elf,advance,encode,q['bank_rows']);initial_rows=len(bank.rows)
 orig={'talk00.dat':origassets['talk00.dat']};cur={'talk00.dat':assets['talk00.dat']};headers={}
 for h in range(16,16+44*struct.unpack_from('<I',oldpack,12)[0],44):
  n=oldpack[h:h+32].split(b'\0')[0].decode();o,z=struct.unpack_from('<II',oldpack,h+32)
  if not n.startswith('talk'):continue
  oo,zz=struct.unpack_from('<II',pack,h+32);need(oo==o and zz<=z,'Member extent');orig[n]=oldpack[o:o+z];cur[n]=pack[oo:oo+zz];headers[n]=(h,o,z)
 before={n:m.read_talk(t) for n,t in orig.items()};current={n:m.read_talk(t) for n,t in cur.items()};copies=collections.defaultdict(list);existing={}
 for n,rs in before.items():
  need(len(rs)==len(current[n]),'Record count')
  for i,(ev,o,b) in enumerate(rs):
   ee,_,bb=current[n][i];need(ee==ev,'Record event');copies[ev,b].append((n,i))
   if b!=bb:
    need((ev,b) not in existing or existing[ev,b]==bb,'Existing variant conflict');existing[ev,b]=bb
 master=m.np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',m.np.MASTER_BLOB);plans,ledger=m.np.make(master,before,m.pl.paginate,advance,encode);oldmap={tuple(r['key']):r for r in q['ledger']};lmap={tuple(r['key']):r for r in ledger};changes=collections.defaultdict(dict);room={n:len(orig[n])-len(cur[n]) for n in orig};accepted=[]
 for k,r in oldmap.items():
  if r['status']=='inserted_static':lmap[k].update(r)
 for p in plans:
  k=tuple(p['key']);s,ev,n,i,o=k
  if oldmap[k]['status']=='inserted_static':continue
  ev0,off,b=before[n][int(i)];need(sha(b)==p['original_sha256'],'Original plan record');new=m.replace(b,p['spans'],bank);cp=copies[ev0,b];d=len(new)-len(b);cnt=collections.Counter(x for x,j in cp)
  if (ev0,b) in existing or any(room[x]<d*v for x,v in cnt.items()):lmap[k].update(status='blocked',reason='existing body or capacity');continue
  for x,j in cp:need(current[x][j][2]==b and j not in changes[x],'Prior record preservation');changes[x][j]=new
  for x,v in cnt.items():room[x]-=d*v
  existing[ev0,b]=new;lmap[k].update(status='inserted_static',reason=None,physical_copies=len(cp),record_sha256=sha(new));accepted.append(k)
 outpack=bytearray(pack);newtalk={}
 for n,ch in changes.items():
  t=m.compact.fixed_member(cur[n],ch,[],len(orig[n]));need(len(t)==len(orig[n])-room[n],'Capacity');newtalk[n]=t
  if n!='talk00.dat':h,o,z=headers[n];struct.pack_into('<I',outpack,h+36,len(t));outpack[o:o+z]=t+bytes(z-len(t))
 # All 18 originals are pinned and their shared original FontB is identical.
 variants=[];edfiles=[]
 for first,last,sthash,edhash,*_ in ds.VARIANTS:
  ed=(dlc/f'DL_JP_{first:02d}.EDAT').read_bytes();start=st.get(ed);need(sha(ed)==edhash and sha(start)==sthash,'DLC variant hash');raw=st.decode(start);a=st.assets(raw)
  need(all(a[n]==origassets[n] for n in res),'DLC font source');need(b'\x01'+be.MARKER not in raw,'DLC bank marker collision')
  variants.append((first,last,edhash,start,raw,a,m.read_talk(a['talk00.dat'])))
  for i in range(first,last):
   p=dlc/f'DL_JP_{i:02d}.EDAT';need(sha(p.read_bytes())==edhash,'DLC copy hash');edfiles.append(p)
 need(len(edfiles)==18 and sha((dlc/'PARAM.PBP').read_bytes())==ds.PBP_SHA,'DLC inventory')
 # Plan DLC using the exact first variant locator, with all other variant copies matched by event/body.
 renamed=copy.deepcopy(master)
 for s in renamed['narrative']['sections']:
  if s['id'].startswith('DLC'):s['id']='OPTIONAL_'+s['id']
 dplans,dledger=m.np.make(renamed,{'talk00.dat':variants[0][-1]},m.pl.paginate,advance,encode)
 dledger={tuple([r['key'][0].removeprefix('OPTIONAL_'),*r['key'][1:]]):r for r in dledger if r['key'][0].startswith('OPTIONAL_')};dchanges=[{} for _ in variants];dcopies=collections.defaultdict(list)
 for v,x in enumerate(variants):
  for i,(ev,o,b) in enumerate(x[-1]):dcopies[ev,b].append((v,i))
 # Propagate prior base TALK00 changes into all exact copies; only alter known record bodies.
 for key,new in existing.items():
  for v,i in dcopies.get(key,[]):dchanges[v][i]=new
 daccepted=[]
 for p in dplans:
  k=tuple([p['key'][0].removeprefix('OPTIONAL_'),*p['key'][1:]])
  if not p['key'][0].startswith('OPTIONAL_'):continue
  _,ev,n,i,o=k;ev0,off,b=variants[0][-1][int(i)];need(sha(b)==p['original_sha256'],'DLC exact plan');cp=dcopies[ev0,b];new=m.replace(b,p['spans'],bank)
  if any(i in dchanges[v] and dchanges[v][i]!=new for v,i in cp):dledger[k].update(status='blocked',reason='DLC copy conflict');continue
  for v,i in cp:dchanges[v][i]=new
  dledger[k].update(status='inserted_static',reason=None,physical_copies=len(cp),record_sha256=sha(new));daccepted.append(k)
 # Rebuild every variant, preserving non-narrative/non-font assets. DLC is optional, not runtime certified.
 dqa=[]
 with tempfile.TemporaryDirectory() as td:
  exe=P(td)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
  raw=ds.rebuild(sraw,{**res,**({'talk00.dat':newtalk['talk00.dat']} if 'talk00.dat' in newtalk else {})});cs=ds.encode(ss,raw,exe);need(len(cs)<=len(os),'Base START extent')
  od=out/'DLC';od.mkdir();shutil.copyfile(dlc/'PARAM.PBP',od/'PARAM.PBP')
  for v,(first,last,eh,start,dr,a,rs) in enumerate(variants):
   # All bank tokens are shorter than original text in aggregate; verify exact capacity before writing.
   dt=m.compact.fixed_member(a['talk00.dat'],dchanges[v],[],len(a['talk00.dat']));raw2=ds.rebuild(dr,{**res,'talk00.dat':dt});cs2=ds.encode(start,raw2,exe)
   for i in range(first,last):
    ed=(dlc/f'DL_JP_{i:02d}.EDAT').read_bytes();new=st.replace_start(ed,cs2);(od/f'DL_JP_{i:02d}.EDAT').write_bytes(new)
   dqa.append(dict(first=first,last=last,physical_records=len(dchanges[v]),start_sha256=sha(cs2),edat_sha256=sha(new),original_talk_bytes=len(a['talk00.dat']),new_talk_bytes=len(dt)))
 # New resident bank is only a staging representation; convert to disk-backed before executing.
 newelf,bqa=bank.elf(m.native.stride112(m.native.native(P('/mnt/data/rc05_work/native.elf').read_bytes())))
 dest=out/'staging.iso';shutil.copyfile(staging,dest);end=(lba*2048+len(newelf)+32767)&~32767
 with dest.open('r+b') as f:
  f.seek(lba*2048);f.write(newelf);f.write(bytes(end-lba*2048-len(newelf)));f.truncate(end);f.seek(49314);f.write(struct.pack('<I',len(newelf))+struct.pack('>I',len(newelf)));f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048));f.seek(508264448);f.write(outpack);f.seek(511639552);f.write(cs);f.write(bytes(len(os)-len(cs)));f.seek(52920);f.write(struct.pack('<I',len(cs))+struct.pack('>I',len(cs)))
 for k,r in dledger.items():lmap[k].update({**r,'key':list(k)})
 counts=collections.Counter(r['status'] for r in lmap.values());need(counts['inserted_static']==910+len(accepted)+len(daccepted),'Coverage count')
 result=dict(iso_sha256=m.file_sha(dest),elf_sha256=sha(newelf),pack_sha256=sha(outpack),start_sha256=sha(cs),bank_rows=len(bank.rows),prior_bank_rows=initial_rows,prior_keys_preserved=910,added_base=len(accepted),added_dlc=len(daccepted),counts=dict(counts),blocked_reasons=dict(collections.Counter(r['reason'] for r in lmap.values() if r['status']=='blocked')),dlc_variants=dqa,aliases={c:{'trail':t,'advance':advance(c)} for c,t in ALIASES.items()},font_hashes={n:sha(b) for n,b in res.items()},ledger=list(lmap.values()),release_allowed=False)
 report.write_text(json.dumps(result,ensure_ascii=False,indent=2));return {k:v for k,v in result.items() if k!='ledger'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('original','staging','oldqa','dlc','out','report'):p.add_argument(n,type=P)
 a=p.parse_args();print(json.dumps(build(a.original,a.staging,a.oldqa,a.dlc,a.out,a.report),ensure_ascii=False,indent=2))
