"""Correct the existing user-supplied translation delta, not distribute ISO or DLC assets."""
from probe import *
from probe_more import codes,inv,width as narr_width,encode,ROW
from native_b import lzs_replay
from fit import width as sys_width
from vcdiff import V
import tempfile,subprocess,json,os
P=Path(__file__).resolve().parent
ROOT=P.parent
OUT=ROOT/'deliverables'
OLD_SHA='2f30069290082aefb0afb56511f3aa6e7e82fa35995a8ae4edc88566449a4221'
BASE_SHA='17634897e593eaa317ebfc2aa44ef88be41bff01af9fca34eba4eb184c24a547'
JP_SHA='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
sha=lambda b:hashlib.sha256(b).hexdigest()
NEW_ROWS={437:(b'UNDERSTAND',b'ENTIENDES','a072ad80b09a17168a0db595dfb43ba0c257cd3258043cb4360b225fcd09e776'),3448:(b'COUNTER',b'CONTRA','75a34275320a773b01a26342bc1c37dcf80429da730441bc70939d2bd57e7956'),3483:(b'NEXT',b'SIG.','e9e8c6a6e1ded9ad7d3d8716f0d583688c9232804864bfc7630c599dac79c474')}
def fix_start_term(raw):
 m=dict(start(raw));v=m['mitem.dat'];a=8+492*120+21
 before=b'Otros \xf0Z Diario de las luchas de Usagi';after=before.replace(b'Usagi',b'Conejo')
 assert v[a:a+40]==before.ljust(40,b'\0') and v[a-21:a].split(b'\0')[0]==b'~@1036@~'
 m['mitem.dat']=v[:a]+after.ljust(40,b'\0')+v[a+40:]
 return start_build(raw,m)
def start_build(old,members):
 n=struct.unpack_from('<I',old)[0];h=bytearray(old[:16+32*n]);o=bytearray()
 for i,(k,b) in enumerate(start(old)):
  o.extend(members[k]);struct.pack_into('<I',h,16+32*i,len(o))
 res=bytes(h+o);assert dict(start(res))==members
 return res
def exact_encode(blob,target):
 new=lzs_replay(blob,target)
 if len(new)>len(blob):
  with tempfile.TemporaryDirectory() as td:
   a,b,c=[Path(td)/n for n in ['raw','replay','exact']];a.write_bytes(target);b.write_bytes(new)
   subprocess.run([str(P/'exact_lzs'),str(a),str(b),str(c),str(len(blob))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);new=c.read_bytes()
 elif len(new)<len(blob):
  need=len(blob)-len(new);mark=new[12];res=bytearray(new[:16]);i=16;pos=0
  while i<len(new):
   l=i;c=new[i];i+=1;n=1
   if c==mark:
    d=new[i];i+=1
    if d!=mark:n=new[i];i+=1
   if need and n>3:
    lit=bytes([x for k in target[pos:pos+n] for x in ([k,k] if k==mark else [k])]);gap=len(lit)-(i-l)
    if 0<gap<=need:res.extend(lit);need-=gap
    else:res.extend(new[l:i])
   else:res.extend(new[l:i])
   pos+=n
  assert not need;struct.pack_into('<I',res,8,len(res)-4);new=bytes(res)
 assert len(new)==len(blob) and dec(new)==target
 return new

def compose_target(v,patches,path):
 # Keep all prior VCDIFF COPY references. Change only explicitly authorized byte ranges.
 changes=sorted(patches);assert all(a+len(b)<=c for (a,b),(c,y) in zip(changes,changes[1:]))
 h_old=hashlib.sha256();h_new=hashlib.sha256();size=v.size;si=pi=0
 with path.open('wb') as fout:
  fout.write(bytes.fromhex('d6c3c40000'))
  for base in range(0,size,4*1024*1024):
   end=min(base+4*1024*1024,size);pos=base;parts=[]
   while pos<end:
    while pi<len(changes) and changes[pi][0]+len(changes[pi][1])<=pos:pi+=1
    while v.sp[si][0]+v.sp[si][1]<=pos:si+=1
    q,k,dp,sr=v.sp[si];assert q<=pos<q+k
    if pi<len(changes) and changes[pi][0]<=pos:
     po,pb=changes[pi];e=min(end,po+len(pb),q+k);data=pb[pos-po:e-po];src=None
    else:
     e=min(end,q+k,changes[pi][0] if pi<len(changes) else size);src=None if sr is None else sr+pos-q;data=v.d[dp+pos-q:dp+e-q] if dp is not None else None
    ln=e-pos;assert ln>0
    old=v.d[dp+pos-q:dp+e-q] if dp is not None else v.s[sr+pos-q:sr+e-q];h_old.update(old);h_new.update(data if src is None else v.s[src:src+ln])
    # Do not concatenate repeatedly for large runs; window data remains bounded.
    parts.append((src,ln,data));pos=e
   copy=[(s,n) for s,n,d in parts if s is not None];sp=min((s for s,n in copy),default=0);sn=max((s+n for s,n in copy),default=0)-sp
   dat=bytearray();ins=bytearray();adr=bytearray()
   for s,n,d in parts:
    if s is None:dat.extend(d);ins.extend(b'\x01'+V(n))
    else:ins.extend(b'\x13'+V(n));adr.extend(V(s-sp))
   body=V(end-base)+b'\0'+V(len(dat))+V(len(ins))+V(len(adr))+dat+ins+adr
   fout.write((b'\x01'+V(sn)+V(sp) if copy else b'\0')+V(len(body))+body)
 assert h_old.hexdigest()==BASE_SHA
 # Verify the output delta by independently reading all of its virtual bytes.
 with path.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as out:
  nv=Virtual(out,v.s);assert nv.size==size;rd=hashlib.sha256()
  for q,k,dp,sr in nv.sp:rd.update(out[dp:dp+k] if dp is not None else v.s[sr:sr+k])
  assert rd.hexdigest()==h_new.hexdigest();assert nv.tree()==v.tree()
  for a,b in changes:assert nv.read(a,len(b))==b
  return {'patch_sha256':sha(out),'patch_bytes':len(out),'source_sha256':JP_SHA,'base_target_sha256':BASE_SHA,'target_sha256':rd.hexdigest(),'target_bytes':size,'ranges':len(changes)}

def do_iso():
 delta=next((ROOT/'upload').glob('*xdelta'));source=P/'source.iso';out=OUT/'Disgaea2_A09Q_PARCIAL_ACUMULATIVO_JP_ES.xdelta'
 with delta.open('rb') as f,source.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as d,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as s:
  assert sha(s)==JP_SHA and sha(d)==OLD_SHA
  v=Virtual(d,s);t=v.tree();read=lambda x:v.read(*t[x]);o,n=t['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=read('/PSP_GAME/SYSDIR/EBOOT.BIN');stpath='/PSP_GAME/USRDIR/START_JP.LZS';stblob=read(stpath);raw=dec(stblob);st=dict(start(raw));pk=dict(nis(read('/PSP_GAME/USRDIR/SCRIPTPACK.DAT')))
  assert struct.unpack_from('<II',e,0x189adc)==(0x3c080039,0x35082800) and struct.unpack_from('<I',e,0x1897ec)[0]==0x2d090000|10640
  refs=collections.defaultdict(list)
  for name,b in {**st,**pk}.items():
   if name.startswith('talk') and name.endswith('.dat'):
    for i,(ev,rb) in enumerate(recs(b)):
     for ix in ids(rb):
      if ix in NEW_ROWS:refs[ix].append([name,i,ev])
  assert [len(refs[i]) for i in NEW_ROWS]==[13,17,17]
  assert {j[2] for j in refs[437]}=={2002243} and all({j[2] for j in refs[i]}=={2002724,2003724} for i in (3448,3483))
  patches=[];rows=[]
  for ix,(bef,aft,h) in NEW_ROWS.items():
   p=0x392800+ix*128;old=e[p:p+128];assert sha(old)==h and old.startswith(b'\x01\x7f\x1d')
   q=old.index(b'\0');assert not any(old[q:]) and old[:q].count(bef)==1
   payload=old[:q].replace(bef,aft);new=payload.ljust(128,b'\0');assert old[:3]==new[:3] and len(new)==128 and len(payload)<128
   def txt(b):return re.sub(rb'\xf0(.)',lambda x:inv[x[1][0]].encode('utf8'),b[3:]).decode('utf8')
   w0=narr_width(txt(old[:q]),st['fontB.fnt'],st['fontB.ftd']);w1=narr_width(txt(payload),st['fontB.fnt'],st['fontB.ftd']);assert w1<=w0 and w1<=340
   patches.append((o+p,new));rows.append({'row':ix,'old_word':bef.decode(),'new_word':aft.decode(),'width_before':w0,'width_after':w1,'references':refs[ix]})
  # Exact prior project corrections for user-authored system strings + width cache.
  sysrows=[]
  for ix,old in [(498,b'Gran explosi\xf0Cn de Usagi'),(1036,b'Diario ilustrado de Usagi')]:
   pos=0x18f000+ix*112;new=old.replace(b'Usagi',b'Conejo');assert e[pos:pos+112]==old.ljust(112,b'\0')
   assert struct.unpack_from('<I',e,0x38cb48)[0]==0x25edfee5 and struct.unpack_from('<II',e,0x38cb64)==(0x3c0e08d4,0x35ce75dc)
   bit=10*(199+ix-283);q=0x38c25c+bit//8;shift=bit%8;val=int.from_bytes(e[q:q+2],'little');before=(val>>shift)&1023;after=sys_width(e,new);assert before==sys_width(e,old)==139 and after==148
   val=(val&~(1023<<shift))|(after<<shift);patches.extend([(o+pos,new.ljust(112,b'\0')),(o+q,val.to_bytes(2,'little'))]);sysrows.append({'marker':ix,'width_before':before,'width_after':after})
  term=fix_start_term(raw);packed=exact_encode(stblob,term);patches.append((t[stpath][0],packed));assert dict(start(dec(packed)))==dict(start(term));print('ISO corrections staged',len(patches),flush=True)
  rep=compose_target(v,patches,out);rep.update({'active_narrative_rows':rows,'system_bank':sysrows,'system_start_term':True,'runtime_certified':False,'scope':'partial; no new graphical, HUD, audio or pagination modifications'});(P/'QA_ISO.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False)+'\n');print('ISO PASS',rep['patch_sha256'],rep['target_sha256'],flush=True)
if __name__=='__main__':do_iso()
