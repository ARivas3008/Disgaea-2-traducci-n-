#!/usr/bin/env python3
"""Experimental A09AS. Requires authenticated JP, A09AR cumulative patch and A09AN DLC.
The output is the complete cumulative xdelta, not an incremental patch."""
import struct,hashlib,mmap,json,zipfile,subprocess,tempfile,ast
from pathlib import Path
from vcdiff import windows,JP_SHA,sha
from iso9660 import iso_files
from native_b import dec,start,nis,atlas,blocks
from hd_graphics import vote,culpable,level,difficulty
W=Path(__file__).resolve().parent
OUT=W/'out';OUT.mkdir(exist_ok=True)
PARENT='5875f116d7577c096c597a83996d4d0f693b0cc31776a32f1f6f08a942e1366e'
DELTA='8c9bc985e3264ab41508b83f3395ce1f13258b923c2b18d71302bdfa87fc44c7'
DLC='07018331dea16e3b5a480b0968ae6b71007b566f9bdee722188365af24f4823e'
N='Disgaea2_RC13D_P21_A09AS_FULL_ISO_Experimental.xdelta'
Z='Disgaea2_A09AS_DLC_ES_18_EDAT.zip'
from compose import compose
def w32(b,p,v):struct.pack_into('<I',b,p,v)
def tokens(s):
 k=s[12];i=16;p=0
 while i<len(s):
  st=i;x=s[i];i+=1;d=0;n=1
  if x==k:
   d=s[i];i+=1
   if d==k:d=0
   else:n=s[i];i+=1;d-=d>k
  yield p,d,n,s[st:i];p+=n
 assert p==struct.unpack_from('<I',s,4)[0]
def replay(old,raw):
 orig=dec(old);assert len(orig)==len(raw)
 k=old[12];out=bytearray(old[:16])
 def lit(x):out.append(x);out.extend(bytes([k]) if x==k else b'')
 for p,d,n,t in tokens(old):
  if raw[p:p+n]==orig[p:p+n] and (not d or raw[p-d:p]==orig[p-d:p]):out.extend(t);continue
  if d and n<=d and raw[p:p+n]==raw[p-d:p-d+n]:out.extend(t);continue
  end=p+n
  while p<end:
   best=0;bd=0
   if end-p>=4:
    needle=raw[p:p+3];low=max(0,p-254);q=raw.rfind(needle,low,p)
    while q>=low:
     dist=p-q;lim=min(dist,end-p,255);ll=3
     if lim>=4:
      while ll<lim and raw[q+ll]==raw[p+ll]:ll+=1
      if ll>best:best=ll;bd=dist
     q=raw.rfind(needle,low,q)
   if best>=4:out.extend((k,bd+(bd>=k),best));p+=best
   else:lit(raw[p]);p+=1
 w32(out,8,len(out)-4);new=bytes(out);assert dec(new)==raw
 overlaps={p:(d,n,t) for p,d,n,t in tokens(old) if d and n>d}
 for p,d,n,t in tokens(new):
  if d and n>d:
   assert overlaps[p]==(d,n,t) and raw[p-d:p+n]==orig[p-d:p+n]
 return new
def compact(old,raw,limit=None):
 with tempfile.TemporaryDirectory(dir=W) as td:
  a,b,c=[Path(td)/x for x in ('raw','old','new')];a.write_bytes(raw);b.write_bytes(old)
  subprocess.run([str(W/'lzs_encode_compat'),str(a),str(b),str(c)],check=True);new=c.read_bytes()
 method='nonoverlap'
 if limit and len(new)>limit:
  new=replay(old,raw);method='replay_exact_old_overlaps_only'
 assert dec(new)==raw
 if limit:assert len(new)<=limit,(len(new),limit)
 if method=='nonoverlap':assert all(not d or n<=d for _,d,n,_ in tokens(new))
 return new,dict(before=len(old),after=len(new),capacity=limit,method=method)
def repl_start(old,member,transform,limit=None):
 raw=dec(old);dic=dict(start(raw));b=dic[member];new,qa=transform(b)
 assert len(b)==len(new)
 n=struct.unpack_from('<I',raw)[0];h=16+32*n
 r=raw[:h]+b''.join(new if k==member else v for k,v in start(raw))
 assert dict(start(r))=={**dic,member:new}
 sn,c=compact(old,r,limit);assert dict(start(dec(sn)))=={**dic,member:new}
 return sn,{'member':member,'graphics':qa,'compression':c}
def change_blocks(b,fs):
 hits=[];before=b
 for i,id in blocks(b):
  if id not in fs:continue
  b,qa=fs[id](b,i);hits.append(qa)
 assert sorted(x['id'] for x in hits)==sorted(fs),hits
 # Same size, and structural headers/palettes unchanged for every target.
 for i,id in blocks(b):
  if id not in fs:continue
  aa=atlas(before,i,0);ab=atlas(b,i,0)
  assert aa['hdr']==ab['hdr'] and aa['uv']==ab['uv'] and aa['tex']==ab['tex'] and aa['pals']==ab['pals']
  for p in aa['paloffs']:assert before[p:p+64]==b[p:p+64]
 return b,hits
def record(b,name):
 n=struct.unpack_from('<I',b,12)[0]
 ts=[t for t in range(16,16+44*n,44) if b[t:t+32].split(b'\0')[0].decode()==name]
 assert len(ts)==1
 t=ts[0];o,s=struct.unpack_from('<II',b,t+32);return t,o,s
def main():
 d=(W/'A09AR.xdelta').read_bytes();assert sha(d)==DELTA
 if not (W/'A09AR.iso').exists():
  with (W/'JP.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,(W/'A09AR.iso').open('wb') as dest:
   assert sha(s)==JP_SHA
   for win in windows(d):
    for t,n,o,p in win:dest.write(d[o:o+n] if o is not None else s[p:p+n])
 qa={'version':'A09AS','status':'experimental, visual scenes pending','parent_sha256':PARENT,'jp_sha256':JP_SHA,'parent_delta_sha256':DELTA,'labels':['APROBADO','RECHAZADO','A FAVOR','EN CONTRA','ASAMBLEA OSCURA','CULPABLE','NIVEL ↑','¡MIRA!','¿AYUDA?','DIFICULTAD'],'master_scale':8,'graphics':{},'video_or_executable_changes':False}
 with (W/'A09AR.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso,(W/'JP.iso').open('rb') as jf,mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ) as jp:
  assert sha(iso)==PARENT and sha(jp)==JP_SHA
  fs=iso_files(iso);js=iso_files(jp);prefix='/PSP_GAME/USRDIR/'
  def get(m,idx,k):p,n=idx[prefix+k];return m[p:p+n]
  jo=dict(nis(get(jp,js,'ANMPACK.DAT')));jv=dec(jo['anm9003.lzs'])
  funcs={9003:lambda b,i:vote(b,i,jv),9004:culpable,9007:difficulty,9002:level}
  an=get(iso,fs,'ANMPACK.DAT');ap,anlen=fs[prefix+'ANMPACK.DAT'];items=dict(nis(an));newitems={};changes=[]
  n=struct.unpack_from('<I',an,12)[0];offsets=sorted(struct.unpack_from('<I',an,t+32)[0] for t in range(16,16+44*n,44))
  for name,id in [('anm9003.lzs',9003),('anm9004.dat',9004),('anm9004.lzs',9004),('anm9007.dat',9007),('anm9007.lzs',9007)]:
   t,p,l=record(an,name);old=items[name];assert old==an[p:p+l]
   raw=dec(old) if name.endswith('.lzs') else old
   new,report=change_blocks(raw,{id:funcs[id]})
   capacity=min((i for i in offsets if i>p),default=len(an))-p
   if name.endswith('.lzs'):new,cc=compact(old,new,capacity)
   else:cc={'before':len(old),'after':len(new),'capacity':capacity,'method':'unchanged_length'};assert len(new)==len(old)<=capacity
   newitems[name]=new;changes.extend([(ap+t+36,struct.pack('<I',len(new))),(ap+p,new)])
   qa['graphics'][name]={'graphics':report,'storage':cc};print(name,cc,flush=True)
  for k,member,ids in [('START_JP.LZS','anm0000.dat',[9002]),('START_VM_JP.LZS','anm0002.dat',[9003,9004])]:
   p,l=fs[prefix+k];limit=min(o for o,n in fs.values() if o>p)-p
   sn,rep=repl_start(iso[p:p+l],member,lambda b:change_blocks(b,{i:funcs[i] for i in ids}),limit)
   needle=struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',l)+struct.pack('>I',l);a=iso.find(needle)
   assert a>=0 and iso.find(needle,a+1)<0 and bytes(iso[a+31:a+31+len(k)])==k.encode()
   changes.extend([(a+8,struct.pack('<I',len(sn))+struct.pack('>I',len(sn))),(p,sn)])
   qa['graphics'][k]=rep;print(k,rep['compression'],flush=True)
  changes.sort()
  assert all(a+len(b)<=c for (a,b),(c,_) in zip(changes,changes[1:]))
  # Verify exact archive contents and directory metadata against old start.
  patch=compose(d,changes);(OUT/N).write_bytes(patch)
  with (W/'A09AS.iso').open('wb') as dest:
   target=hashlib.sha256();total=0
   for win in windows(patch):
    for t,n,o,s in win:
     actual=patch[o:o+n] if o is not None else jp[s:s+n];expected=bytearray(iso[t:t+n]);assert len(expected)==n
     for c,z in changes:
      l=max(t,c);r=min(t+n,c+len(z))
      if r>l:expected[l-t:r-t]=z[l-c:r-c]
     assert actual==expected,(t,n);target.update(actual);dest.write(actual);total+=n
  with (W/'A09AS.iso').open('rb') as ff,mmap.mmap(ff.fileno(),0,access=mmap.ACCESS_READ) as m:
   ix=iso_files(m);assert set(ix)==set(fs)
   after=dict(nis(get(m,ix,'ANMPACK.DAT')));assert after=={**items,**newitems}
   for k in fs:
    if k in [prefix+x for x in ('START_JP.LZS','START_VM_JP.LZS','ANMPACK.DAT')]:continue
    assert ix[k]==fs[k] and get(m,ix,k[len(prefix):])==get(iso,fs,k[len(prefix):]) if k.startswith(prefix) else m[ix[k][0]:ix[k][0]+ix[k][1]]==iso[fs[k][0]:fs[k][0]+fs[k][1]]
  qa.update(iso_sha256=target.hexdigest(),iso_size=total,xdelta_sha256=sha(patch),xdelta_size=len(patch),all_other_bytes_identical=True)
  print('ISO VERIFIED',qa['iso_sha256'],flush=True)
 assert sha((W/'A09AN_DLC.zip').read_bytes())==DLC
 cache={};inventory=[]
 with zipfile.ZipFile(W/'A09AN_DLC.zip') as src,zipfile.ZipFile(OUT/Z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as dst:
  files=[x for x in src.namelist() if x.endswith('.EDAT')];assert len(files)==18
  for name in sorted(files):
   b=src.read(name);entries=dict(nis(b));k='start_jp.lzs';old=entries[k];h=sha(old)
   if h not in cache:
    cache[h]=repl_start(old,'anm0000.dat',lambda b:change_blocks(b,{9002:level}))
   sn,rep=cache[h];t,p,l=record(b,k);assert p+l==len(b)
   head=bytearray(b[:p]);w32(head,t+36,len(sn));a=bytes(head)+sn
   assert dict(nis(a))=={**entries,k:sn}
   dst.writestr(Path(name).name,a);inventory.append({'name':Path(name).name,'before':sha(b),'after':sha(a),'bytes':len(a),'graphics':rep});print(name,flush=True)
 with zipfile.ZipFile(OUT/Z) as z:
  assert z.testzip() is None and len(z.namelist())==18
  for row in inventory:assert sha(z.read(row['name']))==row['after']
 qa.update(dlc_count=18,dlc_variants=len(cache),dlc_zip_sha256=sha((OUT/Z).read_bytes()),dlc_zip_bytes=(OUT/Z).stat().st_size,dlc=inventory)
 (OUT/'A09AS_QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n')
 print('ALL COMPLETE',flush=True)
if __name__=='__main__':main()
