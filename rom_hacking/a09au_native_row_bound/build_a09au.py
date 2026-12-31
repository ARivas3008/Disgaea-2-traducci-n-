#!/usr/bin/env python3
"""Experimental A09AU — cumulative original-source patch; no game content embedded.
Run in work directory with authenticated A09AT input files and original JP ISO."""
import struct,hashlib,mmap,zipfile,tempfile,subprocess,json,collections,os
from pathlib import Path
from vcdiff import windows,sha,JP_SHA
from iso9660 import iso_files
from native_b import nis,start,dec
from compose import compose,encode_window
from reflow import Bank,transform,COUNT,BANK,E,T
W=Path('.').resolve();OUT=W/'out';OUT.mkdir(exist_ok=True)
PARENT='4d74063db416cadc97a331b832759604054f6c322842a861f12cd4488b0c7bb4'
DELTA='8328ffc85ba52788fe8d388cf1f2b42f67a6317ccb86549f746b18d2dfc1580c'
DLC='db5b13c51acfe8366f6b939ff49f8b0e5f15f5edc7d590af1ddf84b1a2400c20'
N='Disgaea2_RC13D_P21_A09AU_FULL_ISO_Experimental.xdelta';Z='Disgaea2_A09AU_DLC_ES_18_EDAT.zip'
ZIP_DATES={'DL_JP_00.EDAT': (2026, 12, 30, 19, 15, 42), 'DL_JP_01.EDAT': (2026, 12, 30, 19, 15, 42), 'DL_JP_02.EDAT': (2026, 12, 30, 19, 15, 42), 'DL_JP_03.EDAT': (2026, 12, 30, 19, 15, 44), 'DL_JP_04.EDAT': (2026, 12, 30, 19, 15, 44), 'DL_JP_05.EDAT': (2026, 12, 30, 19, 15, 46), 'DL_JP_06.EDAT': (2026, 12, 30, 19, 15, 46), 'DL_JP_07.EDAT': (2026, 12, 30, 19, 15, 46), 'DL_JP_08.EDAT': (2026, 12, 30, 19, 15, 48), 'DL_JP_09.EDAT': (2026, 12, 30, 19, 15, 50), 'DL_JP_10.EDAT': (2026, 12, 30, 19, 15, 50), 'DL_JP_11.EDAT': (2026, 12, 30, 19, 15, 50), 'DL_JP_12.EDAT': (2026, 12, 30, 19, 15, 50), 'DL_JP_13.EDAT': (2026, 12, 30, 19, 15, 54), 'DL_JP_14.EDAT': (2026, 12, 30, 19, 15, 54), 'DL_JP_15.EDAT': (2026, 12, 30, 19, 15, 54), 'DL_JP_16.EDAT': (2026, 12, 30, 19, 15, 54), 'DL_JP_17.EDAT': (2026, 12, 30, 19, 15, 58)}
def alg(x,k):return (x+k-1)//k*k
def w32(b,p,v):struct.pack_into('<I',b,p,v)
def lzs(old,raw,capacity=None):
 with tempfile.TemporaryDirectory(dir=W) as td:
  a,b,c=[Path(td)/x for x in ('raw','old','new')];a.write_bytes(raw);b.write_bytes(old)
  subprocess.run([str(W/'lzs_encode_compat'),str(a),str(b),str(c)],check=True);new=c.read_bytes()
 assert dec(new)==raw
 if capacity:assert len(new)<=capacity,(len(new),capacity)
 key=new[12];i=16;p=0
 while i<len(new):
  x=new[i];i+=1
  if x!=key:p+=1;continue
  d=new[i];i+=1
  if d==key:p+=1;continue
  n=new[i];i+=1;d-=d>key;assert 0<n<=d<=p;p+=n
 assert p==len(raw)
 return new
def repl_start(old,newtalk,cap=None):
 r=dec(old);n=struct.unpack_from('<I',r)[0];h=16+n*32;head=bytearray(r[:h]);body=bytearray();dic=dict(start(r));assert dic['fontB.ftd']==T
 for i,(k,v) in enumerate(start(r)):
  if k=='talk00.dat':v=newtalk.ljust(alg(len(newtalk),16),b'\0')
  body+=v;w32(head,16+i*32,len(body))
 q=bytes(head+body);sn=lzs(old,q,cap);a=dict(start(dec(sn)))
 assert a=={**dic,'talk00.dat':newtalk.ljust(alg(len(newtalk),16),b'\0')}
 return sn
def record(b,name):
 n=struct.unpack_from('<I',b,12)[0];ts=[t for t in range(16,16+44*n,44) if b[t:t+32].split(b'\0')[0].decode()==name];assert len(ts)==1
 t=ts[0];o,s=struct.unpack_from('<II',b,t+32);return t,o,s
def patch_pack(pack,bank):
 # A09AT members already independently aligned, new TALK must fit in each slot;
 # otherwise fail, never overwrite adjacent members. Original archive layout stays fixed.
 n=struct.unpack_from('<I',pack,12)[0];offsets=sorted(struct.unpack_from('<I',pack,t+32)[0] for t in range(16,16+44*n,44))
 p=bytearray(pack);changes={};qa={}
 for k,b in nis(pack):
  if not k.startswith('talk'):continue
  t,a,z=record(pack,k);assert z==len(b)
  v,q=transform(b,bank);cap=min((o for o in offsets if o>a),default=len(pack))-a
  assert len(v)<=cap,(k,len(v),cap)
  w32(p,t+36,len(v));p[a:a+len(v)]=v
  if len(v)<z:p[a+len(v):a+z]=bytes(z-len(v))
  changes[k]=v;q['slot_capacity']=cap;qa[k]=q;print(k,q['counts']['changed_groups'],len(v),flush=True)
 out=bytes(p);assert dict(nis(out))=={**dict(nis(pack)),**changes}
 return out,qa
def dr(iso,k,p,n):
 needle=struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',n)+struct.pack('>I',n);a=iso.find(needle);assert a>=0 and iso.find(needle,a+1)<0 and iso[a+31:a+31+len(k)]==k.encode();return a+8
def both(n):return struct.pack('<I',n)+struct.pack('>I',n)
def main():
 d=(W/'A09AT.xdelta').read_bytes();assert sha(d)==DELTA
 assert sha((W/'A09AT_DLC.zip').read_bytes())==DLC
 bank=Bank(E);qa={'version':'A09AU','status':'experimental, dynamic fields and opaque records protected','source_sha256':JP_SHA,'parent_iso_sha256':PARENT,'parent_delta_sha256':DELTA,'layout':{'width_px':340,'expanded_native_row_bytes_including_nul':101,'rows_per_page':3,'render_scale_unchanged':True,'assembly_inline_preserved':True},'tables':{},'dlc':[]}
 with (W/'A09AT.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
  assert sha(iso)==PARENT;fs=iso_files(iso);pref='/PSP_GAME/USRDIR/'
  p,l=fs[pref+'SCRIPTPACK.DAT'];old=iso[p:p+l];new,packqa=patch_pack(old,bank);changes=[(p,new)];qa['tables'].update(packqa)
  sp,sl=fs[pref+'START_JP.LZS'];capacity=min(o for o,n in fs.values() if o>sp)-sp;old=iso[sp:sp+sl];raw=dict(start(dec(old)));assert raw['fontB.ftd']==T
  nt,tq=transform(raw['talk00.dat'],bank);qa['tables']['talk00.dat']=tq;sn=repl_start(old,nt,capacity)
  qa['start']={'old':sl,'new':len(sn),'capacity':capacity};changes.extend([(dr(iso,'START_JP.LZS',sp,sl),both(len(sn))),(sp,sn)]);print('START',qa['start'],flush=True)
  cache={};talkcache={}
  with zipfile.ZipFile(W/'A09AT_DLC.zip') as src,zipfile.ZipFile(OUT/Z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as dst:
   names=sorted(x for x in src.namelist() if x.endswith('.EDAT'));assert len(names)==18
   for name in names:
    b=src.read(name);dic=dict(nis(b));ol=dic['start_jp.lzs'];h=sha(ol)
    if h not in cache:
     raw=dict(start(dec(ol)));oldtalk=raw['talk00.dat'];key=sha(oldtalk)
     if key not in talkcache:talkcache[key]=transform(oldtalk,bank)
     nt,q=talkcache[key];s=repl_start(ol,nt);cache[h]=(s,key)
    s,key=cache[h];t,a,z=record(b,'start_jp.lzs');assert a+z==len(b);head=bytearray(b[:a]);w32(head,t+36,len(s));v=bytes(head)+s
    assert dict(nis(v))=={**dic,'start_jp.lzs':s};zi=zipfile.ZipInfo(Path(name).name,ZIP_DATES[Path(name).name]);dst.writestr(zi,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=5);qa['dlc'].append({'name':Path(name).name,'source_sha256':sha(b),'target_sha256':sha(v),'bytes':len(v),'talk_variant':key,'start_before':z,'start_after':len(s)});print(name,flush=True)
  qa['dlc_talk_variants']={k:q for k,(v,q) in talkcache.items()};qa['dlc_start_variants']=len(cache)
  ep,el=fs['/PSP_GAME/SYSDIR/EBOOT.BIN'];assert iso[ep:ep+el]==E and 0<=len(iso)-(ep+el)<2048 and not any(iso[ep+el:])
  newelf,bq=bank.elf();qa['bank']=bq
  # Bound the actual native writer to 55 glyphs (110 bytes + NUL in 112-byte stride).
  # The 101-byte compiler budget leaves headroom; this is a last-resort safety guard.
  from guard_au import patch_guard
  newelf,guards=patch_guard(newelf);qa['native_guard']=[{'offset':hex(o),'bytes':len(b)} for o,b in guards]
  expected=bytearray(E);expected[0x1897ec:0x1897f0]=newelf[0x1897ec:0x1897f0]
  for o,b in guards:expected[o:o+len(b)]=b
  assert newelf[:len(E)]==expected
  end=alg(ep+len(newelf),2048);extra=newelf[len(E):]+bytes(end-ep-len(newelf));pad=len(iso)-ep-el
  if pad:changes.append((ep+el,extra[:pad]))
  append=extra[pad:]
  changes.extend((ep+o,b) for o,b in guards)
  assert len(append)>0 and len(iso)+len(append)==end
  changes.extend([(dr(iso,'EBOOT.BIN',ep,el),both(len(newelf))),(16*2048+80,both(end//2048)),(ep+0x1897ec,newelf[0x1897ec:0x1897f0])]);changes.sort()
  assert all(a+len(z)<=b for (a,z),(b,_) in zip(changes,changes[1:]))
  patch=compose(d,changes)+encode_window([('add',len(append),append)]);(OUT/N).write_bytes(patch)
  # Independent verification of full output against original source and exact parent overlays,
  # including new append window and the two ISO size fields.
  with (W/'JP.iso').open('rb') as jf,mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ) as jp,(W/'A09AU.iso').open('wb') as dest:
   assert sha(jp)==JP_SHA;hh=hashlib.sha256();total=0
   for win in windows(patch):
    for t,n,o,s in win:
     actual=patch[o:o+n] if o is not None else jp[s:s+n]
     if t>=len(iso):expected=append[t-len(iso):t+n-len(iso)]
     else:
      assert t+n<=len(iso);expected=bytearray(iso[t:t+n])
      for c,z in changes:
       a=max(c,t);b=min(c+len(z),t+n)
       if a<b:expected[a-t:b-t]=z[a-c:b-c]
     assert actual==expected,(t,n);hh.update(actual);dest.write(actual);total+=n
  assert total==end
  with (W/'A09AU.iso').open('rb') as ff,mmap.mmap(ff.fileno(),0,access=mmap.ACCESS_READ) as m:
   ix=iso_files(m);assert set(ix)==set(fs)
   assert ix['/PSP_GAME/SYSDIR/EBOOT.BIN']==(ep,len(newelf)) and m[ep:ep+len(newelf)]==newelf
   assert ix[pref+'START_JP.LZS']==(sp,len(sn)) and m[sp:sp+len(sn)]==sn
   assert m[p:p+l]==new
   for k,(o,n) in fs.items():
    if k in (pref+'START_JP.LZS',pref+'SCRIPTPACK.DAT','/PSP_GAME/SYSDIR/EBOOT.BIN'):continue
    assert ix[k]==(o,n) and m[o:o+n]==iso[o:o+n]
  qa.update(target_iso_sha256=hh.hexdigest(),target_iso_bytes=total,xdelta_sha256=sha(patch),xdelta_bytes=len(patch),non_overlay_bytes_identical=True)
 with zipfile.ZipFile(OUT/Z) as z:
  assert len(z.namelist())==18 and z.testzip() is None
  for row in qa['dlc']:assert sha(z.read(row['name']))==row['target_sha256']
 qa.update(dlc_sha256=sha((OUT/Z).read_bytes()),dlc_zip_bytes=(OUT/Z).stat().st_size)
 # Include no raw game dialogue in published QA. Full counts/IDs, not copyrighted content.
 (OUT/'A09AU_QA.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n')
 print('VERIFIED',qa['target_iso_sha256'],qa['bank'],flush=True)
if __name__=='__main__':main()

