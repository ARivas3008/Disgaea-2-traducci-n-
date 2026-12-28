#!/usr/bin/env python3
"""A09AN experimental, exact A09AL and 18 verified A09AG DLCs required.
No game content embedded. Rebuilds both base and optional DLC archive."""
import struct,hashlib,sys,json,mmap,zipfile,subprocess,tempfile,collections
from pathlib import Path
from build_a09ak import windows,sha,assemble,ELF_ISO,START,END,JP_SHA
from audit_charhelp import iso_files
from test_asm import fix,records,ROW,E,wid,txt,data
from native_b import nis,start,dec
from fit import width
ROOT=Path(__file__).resolve().parent
AL_SHA='9b50dfcc9ee151c3f014b72ed068138b1604fa2087f9cdbc22180dcfef76f6b1'
AL_DELTA='7320ee0d859652b1699463e1250f7de01445d8956fe6debe729d99e121261d54'
OUTPUT=ROOT/'out';OUTPUT.mkdir(exist_ok=True)
N='Disgaea2_RC13D_P21_A09AN_FULL_ISO_Experimental.xdelta'
Z='Disgaea2_A09AN_DLC_ES_18_EDAT.zip'
def w32(b,p,v):struct.pack_into('<I',b,p,v)
def patch_code(e):
 out=bytearray(e);reports=[]
 edits=[(p,0x2404013a,0x2404011c) for p in (0x130218,0x130240,0x1302a4,0x130320)]+[(p,0x24070096,0x240700b4) for p in (0x130224,0x1302b0,0x13032c)]+[(p,0x240700bd,0x24070113) for p in (0x10b300,0x10b418)]
 for p,old,new in edits:
  assert struct.unpack_from('<I',e,p)[0]==old,(hex(p),hex(old));w32(out,p,new);reports.append({'offset':hex(p),'before':hex(old),'after':hex(new)})
 assert out[START:END]==e[START:END]==assemble()
 return bytes(out),reports

def repack_start(raw,changes):
 n=struct.unpack_from('<I',raw)[0];h=16+32*n;head=bytearray(raw[:h]);body=bytearray()
 for i,(k,v) in enumerate(start(raw)):
  d=changes.get(k,v);body+=d;w32(head,16+i*32,len(body))
 out=bytes(head+body);assert dict(start(out))=={**dict(start(raw)),**changes};return out

def label(db):
 orig=db[8:].split(b'\0\0');assert struct.unpack_from('<II',db)==(1105,1105);ls=orig.copy();assert ls[575] in (b'Enem. derrot.',b'Enemigos derrotados');ls[575]=b'Enemigos derrotados'
 # Keep original aligned directory allocation, preserving all 1105 logical entries.
 # Extra trailing NULs may be consumed if restoring six bytes.
 out=db[:8]+b'\0\0'.join(ls[:1105])+b'\0\0';out=out.ljust(len(db),b'\0');assert len(out)==len(db)
 assert out[8:].split(b'\0\0')[:1105]==ls[:1105];return out

def lzs(old,raw):
 with tempfile.TemporaryDirectory(dir=ROOT) as td:
  a,b,c=[Path(td)/i for i in ('raw','old','new')];a.write_bytes(raw);b.write_bytes(old);subprocess.run([str(ROOT/'lzs_encode_compat'),str(a),str(b),str(c)],check=True);new=c.read_bytes()
 assert dec(new)==raw;assert_nonoverlap(new);return new

def assert_nonoverlap(data):
 key=data[12];p=16;pos=0
 while p<len(data):
  x=data[p];p+=1
  if x!=key:pos+=1;continue
  d=data[p];p+=1
  if d==key:pos+=1;continue
  n=data[p];p+=1;d-=d>key
  assert 0<n<=d<=pos,(p,d,n)
  pos+=n
 assert pos==struct.unpack_from('<I',data,4)[0]

def update_start(old):
 r=dec(old);d=dict(start(r));tt,qa,ex=fix(d['talk00.dat']);tt=tt.ljust((len(tt)+15)//16*16,b'\0');newdb=label(d['InProgramTxtDB.dat']);tar=repack_start(r,{'talk00.dat':tt,'InProgramTxtDB.dat':newdb});new=lzs(old,tar)
 nd=dict(start(dec(new)));assert all(nd[k]==v for k,v in d.items() if k not in ('InProgramTxtDB.dat','talk00.dat'))
 # Every assembly record now independent of indirect bank. Non-assembly records byte-exact.
 assert not any(m[0][1:3] in (b'\x7f\x1a',b'\x7f\x1d') for ev,b in records(tt) if 2600000<=ev<2700000 for m in ROW.finditer(b))
 return new,qa,ex

def vint(x):
 r=[x&127];x>>=7
 while x:r.append((x&127)|128);x>>=7
 return bytes(r[::-1])
def encode_window(parts):
 cp=[(s,n) for k,n,s in parts if k=='copy'];lo=min((s for s,n in cp),default=0);hi=max((s+n for s,n in cp),default=0);data=bytearray();ins=bytearray();addr=bytearray();nn=0
 for k,n,s in parts:
  if k=='copy':ins+=b'\x13'+vint(n);addr+=vint(s-lo)
  else:assert len(s)==n;ins+=b'\x01'+vint(n);data+=s
  nn+=n
 body=vint(nn)+b'\0'+vint(len(data))+vint(len(ins))+vint(len(addr))+data+ins+addr
 return (b'\x01'+vint(hi-lo)+vint(lo) if cp else b'\0')+vint(len(body))+body

def compose(d,changes):
 changes=sorted(changes);out=bytearray(d[:5]);
 for win in windows(d):
  ps=[]
  for t,n,o,s in win:
   q=t+n;cur=t
   def old(a,b):
    if b>a:ps.append(('add',b-a,d[o+a-t:o+b-t]) if o is not None else ('copy',b-a,s+a-t))
   for a,b in changes:
    z=a+len(b)
    if a>=q:break
    if z<=cur:continue
    l=max(cur,a);r=min(q,z);old(cur,l);ps.append(('add',r-l,b[l-a:r-a]));cur=r
   old(cur,q)
  out+=encode_window(ps)
 return bytes(out)

def main():
 d=(ROOT/'A09AL.xdelta').read_bytes();assert sha(d)==AL_DELTA;parent=ROOT/'A09AL.iso';e,code=patch_code(E);qa={'version':'A09AN','parent':AL_SHA,'code':code,'runtime_visual':'pending','lzs_policy':'no overlapping LZ references','source_sha256':JP_SHA,'assembly_scope':'2600000–2699999 in talk00.dat only'}
 with parent.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
  assert sha(iso)==AL_SHA;fs=iso_files(iso);p,oldlen=fs['/PSP_GAME/USRDIR/START_JP.LZS'];assert iso[ELF_ISO:ELF_ISO+len(E)]==E
  new,aq,ex=update_start(iso[p:p+oldlen]);qa['iso_assembly']=aq;qa['illustrative_events']=[x[0] for x in ex];qa['start_old_new_size']=[oldlen,len(new)];nextp=min(o for o,n in fs.values() if o>p);assert len(new)<=nextp-p
  needle=struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',oldlen)+struct.pack('>I',oldlen);a=iso.find(needle);assert a>=0 and iso.find(needle,a+1)<0 and bytes(iso[a+31:a+43])==b'START_JP.LZS'
  changes=[(a+8,struct.pack('<I',len(new))+struct.pack('>I',len(new))),(p,new),(ELF_ISO,e)]
  patch=compose(d,changes);(OUTPUT/N).write_bytes(patch)
  # Independent all-output verification from the original JP; compare against parent+exact overlays.
  with (ROOT/'JP.iso').open('rb') as f0,mmap.mmap(f0.fileno(),0,access=mmap.ACCESS_READ) as src,(ROOT/'A09AN.iso').open('wb') as dest:
   assert sha(src)==JP_SHA;target=hashlib.sha256();total=0
   for win in windows(patch):
    for t,n,o,s in win:
     actual=patch[o:o+n] if o is not None else src[s:s+n];expected=bytearray(iso[t:t+n]);assert len(expected)==n
     for c,z in changes:
      l=max(t,c);r=min(t+n,c+len(z))
      if r>l:expected[l-t:r-t]=z[l-c:r-c]
     assert actual==expected,(t,n);target.update(actual);dest.write(actual);total+=n
  qa.update(target_sha256=target.hexdigest(),xdelta_sha256=sha(patch),xdelta_size=len(patch),iso_size=total,all_non_overlay_bytes_identical=True)
 with (ROOT/'A09AN.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  ff=iso_files(m);assert ff['/PSP_GAME/USRDIR/START_JP.LZS']==(p,len(new));assert all(ff[k]==v for k,v in fs.items() if k!='/PSP_GAME/USRDIR/START_JP.LZS');assert m[ELF_ISO+START:ELF_ISO+END]==assemble();assert sha(m)==qa['target_sha256']
 print('ISO VERIFIED',qa['target_sha256'],flush=True)
 cache={};inventory=[];input_manifest=json.loads((ROOT/'dlc_delta/MANIFIESTO.json').read_text());auth={x['file']:x['target_sha256'] for x in input_manifest['entries']}
 with zipfile.ZipFile(OUTPUT/Z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as out:
  for i in range(18):
   name=f'DL_JP_{i:02}.EDAT';b=(ROOT/'dlc_ag'/name).read_bytes();key=sha(b);assert key==auth[name]
   if key not in cache:
    dic=dict(nis(b));s=dic['start_jp.lzs'];sn,dq,_=update_start(s)
    n=struct.unpack_from('<I',b,12)[0];t=next(k for k in range(16,16+44*n,44) if b[k:k+32].split(b'\0')[0]==b'start_jp.lzs');off,sz=struct.unpack_from('<II',b,t+32);assert off+sz==len(b);h=bytearray(b[:off]);w32(h,t+36,len(sn));res=bytes(h)+sn;assert dict(nis(res))=={**dic,'start_jp.lzs':sn};cache[key]=(res,dq)
   res,dq=cache[key];out.writestr(name,res);inventory.append({'file':name,'source_sha256':key,'sha256':sha(res),'bytes':len(res),'assembly':dq});print(name,flush=True)
  assert len(out.namelist())==18
 with zipfile.ZipFile(OUTPUT/Z) as z:
  assert z.testzip() is None
  for row in inventory:assert sha(z.read(row['file']))==row['sha256']
 qa.update(dlc_count=len(inventory),dlc_variants=len(cache),dlc_zip_sha256=sha((OUTPUT/Z).read_bytes()),dlc_zip_bytes=(OUTPUT/Z).stat().st_size,dlc=inventory)
 (OUTPUT/'A09AN_QA.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n');print('ALL COMPLETE',flush=True)
if __name__=='__main__':main()
