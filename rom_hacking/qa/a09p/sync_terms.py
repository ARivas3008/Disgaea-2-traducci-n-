#!/usr/bin/env python3
"""A09P: synchronize verified Conejo system terms across ISO and DLC. Exact extents."""
from scan_plates import *
from native_b import lzs_replay
import zipfile,tempfile,subprocess,shutil,re
BASE='17634897e593eaa317ebfc2aa44ef88be41bff01af9fca34eba4eb184c24a547'
DLC='d11950a49e0f8ecb769793e465884fbab3c256207c33c6a25354db46236a05aa'
BANK=0x18f000; SLOT=112
PACKED_WIDTH=0x38c25c
sys.path.insert(0,'../a09f_audit')
from fit import width
OLD={498:b'Gran explosi\xf0Cn de Usagi',1036:b'Diario ilustrado de Usagi'}
DESC=b'Otros \xf0Z Diario de las luchas de Usagi'
def fix_bank(e):
 target=bytearray(e);rep=[]
 for i,old in OLD.items():
  p=BANK+i*SLOT;new=old.replace(b'Usagi',b'Conejo')
  assert e[p:p+SLOT]==old.ljust(SLOT,b'\0')
  target[p:p+SLOT]=new.ljust(SLOT,b'\0')
  # Verified active packed 10-bit width helper: 199 + (id-283)
  # EBOOT instructions at 0x38cb48..0x38cb9c authenticate range and extraction.
  assert struct.unpack_from('<I',e,0x38cb48)[0]==0x25edfee5
  assert struct.unpack_from('<II',e,0x38cb64)==(0x3c0e08d4,0x35ce75dc)
  bit=10*(199+i-283);q=PACKED_WIDTH+bit//8;shift=bit%8
  value=int.from_bytes(target[q:q+2],'little');before=(value>>shift)&1023
  assert before==width(e,old)
  after=width(e,new);assert 0<=after<=1023
  value=(value&~(1023<<shift))|(after<<shift)
  target[q:q+2]=value.to_bytes(2,'little')
  rep.append(dict(marker=i,bank_offset=p,width_offset=q,width_before=before,width_after=after,old=old.decode('latin1').replace('ðC','ó'),new=new.decode('latin1').replace('ðC','ó')))
 # Check all 993 packed values: two and only two changed.
 def widths(b):
  table=int.from_bytes(b[PACKED_WIDTH:PACKED_WIDTH+(993*10+7)//8],'little')
  return [(table>>(10*j))&1023 for j in range(993)]
 w0,w1=widths(e),widths(target)
 assert [j for j,(x,y) in enumerate(zip(w0,w1)) if x!=y]==[199+i-283 for i in OLD]
 assert b'Usagi' not in target
 return bytes(target),rep
def alter_start(blob):
 raw=dec(blob);m=dict(start(raw));v=m['mitem.dat'];a=8+492*120+21
 assert v[a:a+40]==DESC.ljust(40,b'\0') and v[a-21:a].split(b'\0')[0]==b'~@1036@~'
 d=DESC.replace(b'Usagi',b'Conejo').ljust(40,b'\0')
 out=v[:a]+d+v[a+40:]
 p=16+32*struct.unpack_from('<I',raw)[0]
 for n,r in start(raw):
  if n=='mitem.dat':break
  p+=len(r)
 target=raw[:p]+out+raw[p+len(v):]
 assert dict(start(target))=={**m,'mitem.dat':out}
 assert len(raw)==len(target) and b'Usagi' not in out
 new=lzs_replay(blob,target)
 # Exact compressed extent. If replay expands, the existing exact encoder
 # recompresses just enough; if smaller, expand by replacing short backrefs
 # with equivalent literals (usually unnecessary).
 if len(new)>len(blob):
  with tempfile.TemporaryDirectory() as td:
   a,b,c=[P(td)/n for n in ['raw','replay','exact']];a.write_bytes(target);b.write_bytes(new)
   subprocess.run([str(P('exact_lzs').resolve()),str(a),str(b),str(c),str(len(blob))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   new=c.read_bytes()
 elif len(new)<len(blob):
  need=len(blob)-len(new);mark=new[12];res=bytearray(new[:16]);i=16;pos=0
  while i<len(new):
   l=i;c=new[i];i+=1;n=1
   if c==mark:
    d=new[i];i+=1
    if d!=mark:n=new[i];i+=1
   if need and n>3:
    lit=bytes([x for k in target[pos:pos+n] for x in ([k,k] if k==mark else [k])])
    gap=len(lit)-(i-l)
    if 0<gap<=need:res.extend(lit);need-=gap
    else:res.extend(new[l:i])
   else:res.extend(new[l:i])
   pos+=n
  assert not need;struct.pack_into('<I',res,8,len(res)-4);new=bytes(res)
 assert len(new)==len(blob) and dec(new)==target
 return new,dict(before=sha(blob),after=sha(new),decompressed_member='mitem.dat',record=492,field=1,extent_preserved=True,other_members_unchanged=True)
def fix_credits(m,t):
 # A09L corrected Director in TALK. Two credits variants still display Directora.
 o,z=t['/PSP_GAME/USRDIR/ANMPACK.DAT'];pack=m[o:o+z];changes=[];report=[]
 for name,a,size in pack_members(pack):
  if name not in ('anm8312.dat','anm8608.dat'):continue
  b=pack[a:a+size]
  bi,p,n,h,ts,pals,uv=next(x for x in blocks(b) if x[0]==1 and x[3][0]==6902)
  tex,ww,hh,nb,_,_,flag=ts[3];assert (ww,hh,nb,flag)==(256,256,4,1)
  assert (3,0,0,0,136,0,64,20) in uv
  offset=o+a+p+tex;old=m[offset:offset+32768];q=unsw(old,ww,hh,nb)
  pal=np.frombuffer(b[p+pals[0][0]:p+pals[0][0]+64],np.uint8).reshape(16,4)
  blank=int(q[0,199]);assert pal[blank,3]==0 and not np.any(pal[q[:20,198:200],3])
  assert np.count_nonzero(pal[q[:20,191:198],3])>25
  dst=q.copy();dst[:20,191:198]=blank
  mask=np.ones(q.shape,bool);mask[:20,191:198]=False
  assert np.array_equal(dst[mask],q[mask]);new=sw(dst,4)
  assert len(new)==len(old) and np.array_equal(unsw(new,ww,hh,nb),dst)
  changes.append((offset,new));report.append(dict(member=name,block=1,texture=3,offset=offset,roi=[191,0,7,20],before=sha(old),after=sha(new),old='Directora',new='Director'))
  Image.fromarray(pal[dst]).crop((136,0,200,20)).resize((512,160),Image.Resampling.NEAREST).save('credit_'+name+'.png')
 assert len(changes)==2
 return changes,report
def main():
 dest=P('/mnt/data');dest.mkdir(exist_ok=True)
 # Verify earlier correction and reporter name in selected original events.
 with open('A09O.iso','rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  assert sha(m)==BASE
  t=tree(m);s,sz=t['/PSP_GAME/USRDIR/START_JP.LZS'];e,ez=t['/PSP_GAME/SYSDIR/EBOOT.BIN']
  old=m[e:e+ez];new,bank=fix_bank(old);packed,st=alter_start(m[s:s+sz])
  target=P('A09P.iso');shutil.copyfile('A09O.iso',target)
  credit,credits=fix_credits(m,t);changes=[(s,packed),(e,new)]+credit
  with target.open('r+b') as g:
   for x,b in changes:g.seek(x);g.write(b)
  with target.open('rb') as g,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as v:
   assert tree(v)==t and len(v)==len(m);p=0
   for x,b in sorted(changes):assert v[p:x]==m[p:x] and v[x:x+len(b)]==b;p=x+len(b)
   assert v[p:]==m[p:];h=sha(v)
  print('ISO PASS',h,flush=True)
 oldzip=next(P('inputs').glob('*.zip'));assert sha(oldzip.read_bytes())==DLC
 cache={};dlc=[]
 # Only START member changes; NISPACK header / lengths / DLC specific bytes remain.
 with zipfile.ZipFile(oldzip) as f,zipfile.ZipFile(dest/'Disgaea2_A09P_DLC_ES_18_EDAT.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name in f.namelist():
   raw=f.read(name)
   if not name.upper().endswith('.EDAT'):z.writestr(name,raw);continue
   digest=sha(raw)
   if digest not in cache:
    member,off,size=next((n,x,y) for n,x,y in pack_members(raw) if n.lower()=='start_jp.lzs');packed,result=alter_start(raw[off:off+size]);v=raw[:off]+packed+raw[off+size:]
    assert len(v)==len(raw) and dict(nis(v))=={**dict(nis(raw)),member:packed}
    cache[digest]=(v,result);print('DLC variant PASS',name,flush=True)
   v,r=cache[digest];dlc.append(dict(file=name,old=digest,new=sha(v),start=r));z.writestr(name,v)
 assert len(dlc)==18
 with zipfile.ZipFile(dest/'Disgaea2_A09P_DLC_ES_18_EDAT.zip') as z:
  assert z.testzip() is None
  for d in dlc:assert sha(z.read(d['file']))==d['new']
 qa=dict(base=BASE,target=h,credits=credits,bank=bank,system_start=st,dlc=dlc,dlc_unique_variants=len(cache),all_other_iso_files_preserved=True,all_other_dlc_members_preserved=True,runtime_certified=False)
 P('QA_SYNC.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False));print('PASS',len(dlc),len(cache),flush=True)
if __name__=='__main__':main()
