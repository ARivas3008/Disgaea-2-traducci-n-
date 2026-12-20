#!/usr/bin/env python3
"""A09J dialogue reinsertion from locally owned JP and A09I ISO. No game assets shipped."""
import sys, pathlib as P, struct, re, mmap, collections as C, hashlib, json, string, subprocess, zipfile, shutil
sys.path[:0]=['..','../a09d']
from native_b import nis,start,dec
from inspect_iso import tree
P=P.Path
sha=lambda b:hashlib.sha256(b).hexdigest()
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'; PRIOR='4b5ac1c0a374ab84a6c29b7c3aa0086fc8d5d9fec2031c528cc33c4925c27559'
ROW=re.compile(rb'\x01(?:\x7f\x1a[\x20-\x7e]{3}|[^\x00\x01-\x1f]+)\x00')
BANK=0x241800; N=10529; COUNT=1611756; BASE=1612508
JAP=re.compile('[\u3041-\u3096\u30a1-\u30fa\u3400-\u9fff]')
def recs(b):
 n,m=struct.unpack_from('<II',b);assert n==m;h=8+n*32
 os=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(n)]+[len(b)-h]
 return [(struct.unpack_from('<I',b,12+i*32)[0],h+os[i],b[h+os[i]:h+os[i+1]]) for i in range(n)]
def fixedtalk(b,ed):
 rr=recs(b);n=len(rr);h=bytearray(b[:8+n*32]);out=bytearray()
 assert rr[0][1]==len(h)
 for i,(ev,off,body) in enumerate(rr):
  struct.pack_into('<I',h,8+i*32,len(out));out.extend(ed.get(i,body))
 ans=bytes(h+out);ar=recs(ans)
 assert len(ar)==n and all(e==e2 and ed.get(i,x)==y for i,((e,o,x),(e2,o2,y)) in enumerate(zip(rr,ar)))
 assert all(ans[12+i*32:40+i*32]==b[12+i*32:40+i*32] for i in range(n))
 return ans
def parts(b):
 spans=[]
 for m in ROW.finditer(b):
  if spans and b[spans[-1][1]:m.start()] in (b'',b'\x02'):spans[-1]=(spans[-1][0],m.end())
  else:spans.append((m.start(),m.end()))
 out=[];p=0
 for a,z in spans:out.extend([b[p:a],b[a:z]]);p=z
 out.append(b[p:]);return out
def combine(ctrl,txt):
 assert len(ctrl)==len(txt)+1
 return b''.join(x for z in zip(ctrl,txt+[b'']) for x in z)
def unpack_iso(m):
 t=tree(m);r=lambda n:m[t[n][0]:sum(t[n])];s=dict(start(dec(r('/PSP_GAME/USRDIR/START_JP.LZS'))))
 p=dict(nis(r('/PSP_GAME/USRDIR/SCRIPTPACK.DAT')))
 return t,s,p,{n:recs(b) for n,b in {**p,**s}.items() if n.startswith('talk') and n.endswith('.dat')},r
def masters():
 t=P('repo/DISGAEA2_Game_Script_ES_DLC_V90_P09.txt').read_text(encoding='utf-8-sig')
 rx=re.compile(r'^\[Evento (\d+) \| ([^|]+?) \| registro (\d+) \| (0x[0-9a-fA-F]+) \| ([^\]]+)\]$',re.M)
 ms=list(rx.finditer(t));assert len(ms)==1704
 out={}
 for i,m in enumerate(ms):
  ev,n,r,_,_=m.groups();s=t[m.end():ms[i+1].start() if i+1<len(ms) else len(t)]
  s=re.split(r'\n(?:\[[A-Z]+[0-9A-Z]*\] |={10,})',s)[0].strip()
  out[(int(ev),n,int(r))]=s
 return out
def compress(raw,old):
 m=old[12];data=subprocess.run(['./compress_opt',str(m)],input=raw,stdout=subprocess.PIPE,check=True).stdout
 out=bytearray(old[:16]);struct.pack_into('<II',out,4,len(raw),len(data)+12);out+=data
 assert dec(out)==raw;return bytes(out)
def start_replace(raw,changes):
 n=struct.unpack_from('<I',raw)[0];h=bytearray(raw[:16+32*n]);o=bytearray()
 for i,(k,b) in enumerate(start(raw)):
  o.extend(changes.get(k,b));struct.pack_into('<I',h,16+32*i,len(o))
 res=bytes(h+o);assert dict(start(res))=={**dict(start(raw)),**changes};return res
def nis_replace(b,changes,allow_end=False):
 n=struct.unpack_from('<I',b,12)[0];desc=[(16+44*i,k,o,z) for i,(k,o,z) in enumerate((b[16+i*44:48+i*44].split(b'\0')[0].decode(),*struct.unpack_from('<II',b,48+i*44)) for i in range(n))]
 out=bytearray(b)
 for t,k,o,z in desc:
  if k not in changes:continue
  new=changes[k];end=min((x for _,_,x,_ in desc if x>o),default=len(b))
  if len(new)>end-o:assert allow_end and end==len(b),(k,len(new),end-o)
  struct.pack_into('<I',out,t+36,len(new));out[o:o+len(new)]=new
  if len(new)<z:out[o+len(new):o+z]=bytes(z-len(new))
  if allow_end and end==len(b):del out[o+len(new):]
 assert dict(nis(out))=={**dict(nis(b)),**changes}
 return bytes(out)
def dir_positions(m):
 d={}
 def walk(l,s,p):
  i=l*2048;end=i+s
  while i<end:
   n=m[i]
   if not n:i=(i//2048+1)*2048;continue
   x=m[i:i+n];l2,z=struct.unpack_from('<I',x,2)[0],struct.unpack_from('<I',x,10)[0];k=x[33:33+x[32]].decode('ascii')
   if k not in ('\0','\1'):
    q=p+'/'+k.split(';')[0]
    if x[25]&2:walk(l2,z,q)
    else:d[q]=i
   i+=n
 x=m[16*2048+156:16*2048+190];walk(struct.unpack_from('<I',x,2)[0],struct.unpack_from('<I',x,10)[0],'');return d
def main():
 M=masters();rlist=[x.split('\t') for x in P('repo/RESIDUALES_DIALOGOS.tsv').read_text().splitlines()[1:] if x.startswith('ISO\t')];assert len(rlist)==249
 with open('../JP.iso','rb') as jf,open('A09I.iso','rb') as kf,mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ) as j,mmap.mmap(kf.fileno(),0,access=mmap.ACCESS_READ) as k:
  assert sha(j)==JP and sha(k)==PRIOR
  jt,js,jp,jorig,jread=unpack_iso(j);kt,ks,kp,kcur,kr=unpack_iso(k);e=kr('/PSP_GAME/SYSDIR/EBOOT.BIN')
  assert struct.unpack_from('<I',e,COUNT)[0]==0x2d090000|N
  assert struct.unpack_from('<II',e,BASE)==(0x3c080024,0x35081800)
  b0=[e[BANK+i*128:BANK+(i+1)*128] for i in range(N)];assert all(b[:3]==b'\x01\x7f\x1d' for b in b0)
  bank=list(b0);index={b:i for i,b in enumerate(bank)}
  codes={c:0x5c+i+(0x5c+i>=0x7f) for i,c in enumerate(string.printable[:95]) if 32<=ord(c)<=126}
  codes.update({c:0x40+i for i,c in enumerate('áéíóúÁÉÍÓÚñÑüÜäàìùāō')});codes.update({c:0x54+i for i,c in enumerate('¡¿«»º—·–')});inv={v:k for k,v in codes.items()}
  fnt,ftd=ks['fontB.fnt'],ks['fontB.ftd']
  def width(c):
   q=0x2360+codes[c];g=struct.unpack_from('<H',fnt,q*2)[0];w=15-(struct.unpack_from('<H',ftd,q*2)[0]>>8);assert g and 0<w<=15,(c,g,w);return w
  def token(payload):
   assert len(payload)<=124 and b'\0' not in payload and b'\x7f' not in payload
   raw=(b'\x01\x7f\x1d'+payload+b'\0').ljust(128,b'\0')
   if raw not in index:index[raw]=len(bank);bank.append(raw)
   i=index[raw];return b'\x01\x7f\x1a'+bytes([32+i//95**2,32+(i//95)%95,32+i%95])+b'\0'
  def payload(t):
   # Preserve exact editorial spans. F0 accented glyphs; approved proportional width and native capacity.
   t=' '.join(t.split());t=t.replace('…','...').replace('“','«').replace('”','»').replace('’',"'")
   words=t.split();ls=[];line=''
   def fits(s):return len(s)*2+1<=101 and sum(map(width,s))<=340
   for w in words:
    assert fits(w),w
    n=(line+' '+w).strip()
    if fits(n):line=n
    else:ls.append(line);line=w
   ls.append(line);assert ' '.join(ls)==t
   def r(s):return token(b''.join(bytes([ord(c)]) if 32<=ord(c)<=126 else bytes([0xf0,codes[c]]) for c in s))
   return b'\x02'.join(b''.join(r(x) for x in ls[i:i+3]) for i in range(0,len(ls),3))
  def compact(txt):
   def fn(m):
    r=m[0][1:-1]
    if len(r)>5 and len(r)%2==0 and all(r[i]==0xf0 and r[i+1] in inv for i in range(0,len(r),2)) and len(r)+1<=101:
     v=''.join(inv[r[i]] for i in range(1,len(r),2))
     if sum(map(width,v))<=340:
      z=b''.join(bytes([ord(c)]) if 32<=ord(c)<=126 else bytes([0xf0,codes[c]]) for c in v)
      return token(z)
    return m[0]
   return ROW.sub(fn,txt)
  byev=C.defaultdict(list);g=C.defaultdict(list)
  for n,l in jorig.items():
   for i,(ev,_,b) in enumerate(l):byev[ev].append((n,i,b,kcur[n][i][2]))
  for _,n,i,ev,_,_ in rlist:
   i=int(i);ev=int(ev);b=jorig[n][i][2];assert kcur[n][i][2]==b;g[(ev,b)].append((n,i))
  assert len(g)==48
  edits=C.defaultdict(dict);made=[];dlc_text=None;dlc_jp=None
  for (ev,b),copies in sorted(g.items(),key=lambda x:(x[0][0],x[1])):
   pp=parts(b);don=[(n,i,bo,bc) for n,i,bo,bc in byev[ev] if bo!=bc and parts(bo)[1::2]==pp[1::2]]
   if don:
    n,i,bo,bc=don[0];po=parts(bo);pc=parts(bc);assert po[::2]==pc[::2] and len(po)==len(pp),(ev,n,i)
    tx=[compact(z) for z in pc[1::2]];method='copy_text_spans_only';source=[n,i]
   else:
    n,i=copies[0];raw=M[ev,n,i];lines=[z.strip() for z in raw.splitlines() if z.strip()]
    if ev==2002041:
     assert len(pp[1::2])==2 and lines[-1].startswith('Interlocutor no identificado:')
     lines=[re.sub(r'^[^:]+:\s*','',lines[0])]+lines[1:-1]+[re.sub(r'^[^:]+:\s*','',lines[-1])]
     turns=[' '.join(lines[:-1]),lines[-1]]
    else:
     turns=[re.sub(r'^[^:]+:\s*','',l) if re.match(r'^(?:Adell|Rozalin|Tink|Hanako|Taro|Interlocutor no identificado[^:]*):',l) else l for l in lines]
    assert len(turns)==len(pp[1::2]),(ev,len(turns),len(pp[1::2]),raw)
    tx=[payload(z) for z in turns];method='master';source=[n,i]
   z=combine(pp[::2],tx);assert parts(z)[::2]==pp[::2] and z!=b
   for n,i in copies:edits[n][i]=z
   if ev==3014011:dlc_text=tx;dlc_jp=pp[1::2]
   made.append(dict(event=ev,records=copies,method=method,source=source,source_sha=sha(b),target_sha=sha(z),opaque_controls_preserved=True))
  assert sum(map(len,edits.values()))==249 and len(bank)<32767
  rep={n:fixedtalk(kp[n],v) for n,v in edits.items() if n!='talk00.dat'}
  pack=nis_replace(kr('/PSP_GAME/USRDIR/SCRIPTPACK.DAT'),rep)
  sc=kr('/PSP_GAME/USRDIR/START_JP.LZS');raw=dec(sc);talk=fixedtalk(ks['talk00.dat'],edits['talk00.dat']);sc2=compress(start_replace(raw,{'talk00.dat':talk}),sc)
  # Append new bank after all prior bytes (including transition code and other text). All old rows and other bytes preserved.
  e2=bytearray(e);base=(len(e2)+2047)//2048*2048
  struct.pack_into('<I',e2,COUNT,0x2d090000|len(bank));struct.pack_into('<II',e2,BASE,0x3c080000|(base>>16),0x35080000|(base&65535))
  e2.extend(bytes(base-len(e2)));e2.extend(b''.join(bank));assert e2[base:base+N*128]==b''.join(b0)
  print('text groups',len(made),'rows',len(bank),'pack',len(pack),'START',len(sc2),'ELF',len(e2),flush=True)
  files={'/PSP_GAME/USRDIR/SCRIPTPACK.DAT':pack,'/PSP_GAME/USRDIR/START_JP.LZS':sc2,'/PSP_GAME/SYSDIR/EBOOT.BIN':bytes(e2)}
  # Modify ISO only member extents and directory records, append to the last file.
  dp=dir_positions(k);out=P('A09J_text.iso');shutil.copyfile('A09I.iso',out)
  with out.open('r+b') as fo:
   for n,b in files.items():
    o,z=kt[n];end=min([w for w,l in kt.values() if w>o]+[len(k)]);assert len(b)<=end-o or n.endswith('SYSDIR/EBOOT.BIN'),(n,len(b),end-o)
    fo.seek(o);fo.write(b)
    if len(b)<z:fo.write(bytes(z-len(b)))
    fo.seek(dp[n]+10);fo.write(struct.pack('<I',len(b))+struct.pack('>I',len(b)))
   total=(kt['/PSP_GAME/SYSDIR/EBOOT.BIN'][0]+len(e2)+2047)//2048*2048;fo.truncate(total);fo.seek(16*2048+80);fo.write(struct.pack('<I',total//2048)+struct.pack('>I',total//2048))
  # DLC only the inherited record (all five unique variants); preserve each individual native control span.
  dz=zipfile.ZipFile(next(P('inputs').rglob('*.zip')));do=P('private_dlc');do.mkdir(exist_ok=True);cache={};drep=[]
  for i in range(18):
   n=f'DL_JP_{i:02d}.EDAT';b=dz.read(n);h=sha(b)
   if h not in cache:
    z=dict(nis(b));sc=z['start_jp.lzs'];raw=dec(sc);s=dict(start(raw));rs=recs(s['talk00.dat']);ev,_,body=rs[1245];assert ev==3014011
    q=parts(body);assert q[1::2]==dlc_jp,(i,ev)
    target=combine(q[::2],dlc_text);assert parts(target)[::2]==q[::2]
    newtalk=fixedtalk(s['talk00.dat'],{1245:target});newstart=compress(start_replace(raw,{'talk00.dat':newtalk}),sc)
    cache[h]=nis_replace(b,{'start_jp.lzs':newstart},True)
   dest=cache[h];(do/n).write_bytes(dest);drep.append(dict(file=n,before=h,after=sha(dest),record=1245,event=3014011))
  if 'PARAM.PBP' in dz.namelist():(do/'PARAM.PBP').write_bytes(dz.read('PARAM.PBP'))
  # Full readback all records and all references in the resulting ISO and DLC.
  with out.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as om:
   ot,os,op,orr,oread=unpack_iso(om);assert set(ot)==set(kt)
   nrefs=0
   for n,rs in kcur.items():
    assert len(orr[n])==len(rs)
    for i,(ev,_,b) in enumerate(rs):
     ev2,_,x=orr[n][i];assert ev==ev2 and x==edits[n].get(i,b),(n,i)
     for m in re.finditer(rb'\x01\x7f\x1a([\x20-\x7e]{3})\x00',x):
      ix=sum((v-32)*95**(2-j) for j,v in enumerate(m[1]));assert ix<len(bank) and bank[ix][:3]==b'\x01\x7f\x1d';nrefs+=1
   for p in kt:
    if p not in files:assert oread(p)==kr(p),p
   assert oread('/PSP_GAME/SYSDIR/EBOOT.BIN')==e2
   outsha=sha(om)
  qa=dict(base_sha=PRIOR,iso_sha=outsha,records=249,groups=48,events=46,bank_before=N,bank_after=len(bank),bank_base=hex(base),base_refs_verified=nrefs,changes=made,dlc=drep,dlc_unique=len(cache),all_other_records_preserved=True,all_other_iso_files_preserved=True,static_only=True)
  P('QA_NARRATIVE.json').write_text(json.dumps(qa,indent=2));print('PASS',outsha,'DLC',len(cache),'refs',nrefs,flush=True)
if __name__=='__main__':main()
