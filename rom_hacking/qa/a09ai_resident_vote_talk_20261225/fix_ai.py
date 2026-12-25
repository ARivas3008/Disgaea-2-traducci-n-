"""A09AI incremental repairs to the user's A09AH localization. No new art.
Copy already approved indexed lettering to the resident duplicate, retain all
unrelated data, prevent native 112-byte TALK row storage overflow.
"""
from reflow_ag import *
import native_b as nb
from probe_more import encode
import numpy as np
base.AA='3529b6dfe4dd577f9740babb69cf32315bbf26d246cdf902e0d1d583a4d1c9a8'
PATCH='2edaf6735d52d8591bf0357427026483bfeea0f180871b99e58f621969d6e070'
def singleton(x,ind):
 p=16
 for i in range(ind):p+=struct.unpack_from('<I',x,p)[0]
 sz=struct.unpack_from('<I',x,p)[0]
 return struct.pack('<I',1)+b'\0'*12+x[p:p+sz],p,sz
def vote(vm,pack):
 raw=nb.dec(vm); members=dict(start(raw)); table=members['anm0002.dat']
 dst,p,n=singleton(table,30); src=dec(dict(nis(pack))['anm9003.lzs'])
 d,s=nb.atlas(dst,0,0),nb.atlas(src,0,0)
 assert d['hdr'][0]==s['hdr'][0]==9003 and d['uv']==s['uv']
 assert (d['w'],d['h'],d['nb'])==(s['w'],s['h'],s['nb'])==(256,256,4)
 assert [dst[x:x+z] for x,(_,z) in zip(d['paloffs'],d['pals'])]==[src[x:x+z] for x,(_,z) in zip(s['paloffs'],s['pals'])]
 uv={i:r[4:] for i,r in d['uv']};a=nb.unsw(d['raw'],256,256,4);b=nb.unsw(s['raw'],256,256,4);out=bytearray(dst);bounds={}
 for i in (11,12,13):
  x,y,w,h=uv[i];a[y:y+h,x:x+w]=b[y:y+h,x:x+w];yy,xx=np.where(a[y:y+h,x:x+w]!=0)
  bounds[str(i)]={'tile':[x,y,w,h],'ink':[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)]}
 out[d['o']:d['o']+len(d['raw'])]=nb.sw(a,4)
 so=struct.unpack_from('<9I',src,40);do=struct.unpack_from('<9I',dst,40);logs=[]
 for i in range(187):
  f,g=[struct.unpack_from('<6H',r,16+o[2]+i*12) for r,o in [(src,so),(dst,do)]]
  if f[2] not in (11,12,13):continue
  assert f[2:4]==g[2:4]
  si=16+so[6]+16*f[3];di=16+do[6]+16*g[3]
  old,new=[struct.unpack_from('<8h',r,j) for r,j in [(dst,di),(src,si)]]
  assert old[6:]==new[6:]==(0,0)
  out[di:di+12]=src[si:si+12];logs.append({'transform':f[3],'uv':f[2],'before':old,'after':new})
 assert len(logs)==32 and len({x['transform'] for x in logs})==32
 assert nb.atlas(out,0,0)['uv']==d['uv']
 nt=table[:p]+out[16:]+table[p+n:];assert len(nt)==len(table)
 new=replace_start(raw,'anm0002.dat',nt)
 return base.exact_encode(vm,new),{'member':'START_VM_JP.LZS/anm0002.dat','block':9003,'indexed_4bpp':True,'palette_identical':True,'tile_bounds':bounds,'transforms':logs,'stable_screen_width_approx':[222,250],'stable_height_approx':55.5}
def ng(t):
 i=n=0
 while i<len(t):i+=2 if t[i]>=128 else 1;n+=1
 return n
def labels(raw,e):
 ss=dict(start(raw)); db=ss['InProgramTxtDB.dat'];parts=db[8:].split(b'\0\0')
 out=[]
 for i in (575,1004,1015):
  assert parts[i] in (b'Enem. derrot.',b'Enemigos derrotados')
  old=parts[i];parts[i]=b'Enem. derrot.';out.append([i,awidth(e,old),awidth(e,parts[i])])
 new=(db[:8]+b'\0\0'.join(parts)).ljust(len(db),b'\0')
 assert len(new)==len(db) and new[8:].split(b'\0\0')[:1105]==parts[:1105]
 return replace_start(raw,'InProgramTxtDB.dat',new),out
ROW2=re.compile(rb'\x01(?:\x7f\x1a[\x20-\x7e]{3}|\x7f\x1d[^\x00\x01-\x1f]+|[^\x00\x01-\x1f]+)\x00')
def reflow_talk(name,b,e,fn,ft,lookup,keep_size=False):
 rs=recs(b);h=8+32*len(rs);head=bytearray(b[:h]);body=bytearray(b[h:h+struct.unpack_from('<I',b,8)[0]])
 report=C.Counter();yuki=None
 # Direct compact rows use the same payload parser as a bank row.
 def row(t):
  return bank_ref(lookup[t]) if t in lookup else b'\x01\x7f\x1d'+t+b'\0'
 def fits(t):return ng(t)<=55 and len(t)<=100 and awidth(e,t)<=320
 def plan(lines):
  sentence=b' '.join(lines)
  words=sentence.split(b' ');n=len(words);dp=[None]*(n+1);dp[n]=(0,0,[])
  for i in range(n-1,-1,-1):
   for j in range(i+1,n+1):
    t=b' '.join(words[i:j])
    if not fits(t):break
    if dp[j] is None:continue
    score=(1+dp[j][0],len(row(t))+dp[j][1])
    if dp[i] is None or score<dp[i][:2]:dp[i]=(*score,[t]+dp[j][2])
  assert dp[0] is not None and b' '.join(dp[0][2])==sentence
  # Within the same page budget, prefer already present dictionary rows.
  budget=3*len(page_pattern(dp[0][0]))
  @lru_cache(None)
  def compact(i,remain):
   if i==n:return (0,0,[])
   if not remain:return None
   best=None
   for j in range(i+1,n+1):
    t=b' '.join(words[i:j])
    if not fits(t):break
    q=compact(j,remain-1)
    if q is None:continue
    score=(len(row(t))+q[0],1+q[1])
    if best is None or score<best[:2]:best=(*score,[t]+q[2])
   return best
  chosen=compact(0,budget)
  assert chosen and b' '.join(chosen[2])==sentence
  return chosen[2]
 for k,(ev,rb) in enumerate(rs):
  pos=0;dest=bytearray()
  for rr,pages,end in groups(rb):
   cl=[classify(e,m[0][1:-1]) for m in rr]
   is_yuki=name=='talk06_jp.dat' and k==922 and rr[0].start()==1599
   bad=[(typ,ix,t) for typ,ix,t in cl if typ=='bank' and ng(t)>55]
   if not bad and not is_yuki:continue
   a,z=rr[0].start(),rr[-1].end();dest+=rb[pos:a];pos=z
   if is_yuki:
    assert ev==602 and pages==(3,1)
    texts=['Para un ninja, lo esencial es el espíritu, gozaru.','Más aún para una ninja tan inexperta como servidora,','lo primero es cultivar la actitud adecuada cada día...']
    lines=[encode(t) for t in texts];assert all(len(t)<=110 for t in lines)
    enc=[b'\x01'+t+b'\0' for t in lines];yuki={'event':ev,'record':k,'page':[3],'row_glyphs':[len(t)//2 for t in lines],'row_px':[getw(e,fn,ft,'inline',t) for t in lines],'minimal_rewording':True}
   else:
    assert end in (b'\x02',b'\x03') and all(typ=='bank' for typ,ix,t in cl)
    for typ,ix,t in cl:
     if ix<N1:assert slot(e,ix,B1)==t
    lines=plan([t for typ,ix,t in cl]);enc=[row(t) for t in lines]
    assert all(fits(t) for t in lines)
    report['unsafe_rows_before']+=len(bad);report['groups_changed']+=1;report['old_pages']+=len(pages);report['new_pages']+=len(page_pattern(len(lines)));report['direct_compact_rows']+=sum(t not in lookup for t in lines)
   dest+=b''.join(x+(b'\x02' if (j+1)%3==0 and j+1<len(enc) else b'') for j,x in enumerate(enc))
  dest+=rb[pos:]
  struct.pack_into('<I',head,8+32*k,len(body));body+=dest
 out=bytes(head+body)
 if keep_size:
  if len(out)>len(b):
   ex=len(out)-len(b);assert out.endswith(b'\0'*(ex+1)),('START capacity',ex)
   out=out[:-ex]
  else:out=out.ljust(len(b),b'\0')
 assert len(recs(out))==len(rs)
 assert [x[0] for x in recs(out)]==[x[0] for x in rs]
 for i,(ev,rb) in enumerate(recs(out)):
  for m in ROW2.finditer(rb):
   t=m[0][1:-1]
   if t.startswith(b'\x7f\x1d'):typ='bank';t=t[2:]
   else:typ,ix,t=classify(e,t)
   if typ=='bank':
    report['bank_rows_checked']+=1;assert ng(t)<=55,(name,i,ng(t))
   elif typ=='inline':report['inline_rows_checked']+=1;assert len(t)<=110,(name,i,len(t))
 report['size_delta']=len(out)-len(b)
 return out,dict(report),yuki
def main(src,old,out):
 with src.open('rb') as f,old.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  assert base.sha(s)==base.JP and base.sha(d)==PATCH
  v=Virtual(d,s);tree=v.tree();p=lambda n:'/PSP_GAME/'+('SYSDIR/' if n=='EBOOT.BIN' else 'USRDIR/')+n
  read=lambda n:v.read(*tree[p(n)])
  e=read('EBOOT.BIN');raw=dec(read('START_JP.LZS'));st=dict(start(raw));sc=read('SCRIPTPACK.DAT');sp=dict(nis(sc));fn,ft=st['fontB.fnt'],st['fontB.ftd']
  lookup={slot(e,i):i for i in range(N1) if slot(e,i)==slot(e,i,B1)}
  nr,label=labels(raw,e);reports={};repl={};yuki=None
  for name,b in {**st,**sp}.items():
   if not name.startswith('talk') or not name.endswith('.dat'):continue
   new,rep,y=reflow_talk(name,b,e,fn,ft,lookup,name in st)
   reports[name]=rep;print(name,rep,flush=True)
   if y:yuki=y
   if new!=b:
    if name in st:nr=replace_start(nr,name,new)
    else:repl[name]=new
  assert yuki
  print('Compressing START and resident vote duplicate',flush=True)
  ns=base.exact_encode(read('START_JP.LZS'),nr);nv,vr=vote(read('START_VM_JP.LZS'),read('ANMPACK.DAT'))
  nsc=repack_nis(sc,repl)
  changes=[(tree[p(k)][0],b) for k,b in [('START_JP.LZS',ns),('START_VM_JP.LZS',nv),('SCRIPTPACK.DAT',nsc)]]
  print('Compose cumulative patch',flush=True)
  res=base.compose(v,changes,out);res['A09AH_iso_sha256']=res.pop('A09AA_iso_sha256')
  res.update({'assembly_vote':vr,'assembly_labels':label,'yukimaru':yuki,'talk_tables':reports,'eboot_audio_other_iso_files_unchanged':True,'zombie_asset_identical_and_registered_in_user_state':True,'zombie_runtime_pending':True,'runtime_certified':False})
  out.with_suffix('.qa.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n')
  print('FINISHED',res['patch_bytes'],res['patch_sha256'],flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
