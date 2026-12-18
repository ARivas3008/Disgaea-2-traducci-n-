from patch_dlc import *
def hash_file(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for block in iter(lambda:f.read(1<<20),b''):h.update(block)
 return h.hexdigest()
def iso_start(path):
 with open(path,'rb') as f:
  f.seek(52920);n=u(f.read(4));f.seek(511639552);return f.read(n)
def blocks(b):
 n=u(b);p=16;z=[]
 for i in range(n):
  l=u(b,p);assert l>=4 and p+l<=len(b);z.append(b[p:p+l]);p+=l
 print('ANM padding',len(b)-p,flush=True);assert not any(b[p:]);return z,b[p:]
def anmsync(j,e,q,v):
 a,at=blocks(j);s,st=blocks(e);d,dt=blocks(q);p,pt=blocks(v)
 assert len(a)==len(s) and len(d)==len(p) and q[:16]==v[:16]
 changed=[];skipped=[]
 for i,(before,after) in enumerate(zip(a,s)):
  if before==after:continue
  matches=[k for k,r in enumerate(d) if r==before]
  if len(matches)==1:
   k=matches[0]
   assert p[k] in (before,after)
   if p[k]!=after:p[k]=after;changed.append([i,k])
  else:skipped.append(i)
 return v[:16]+b''.join(p)+pt,changed,skipped
def table_sync(j,e,q,v):
 assert len(j)==len(e)==len(q)==len(v) and j[:8]==e[:8]==q[:8]==v[:8]
 n=u(j);rs=(len(j)-8)//n;assert rs>=1
 off=8+n*rs;assert not any(j[off:]+e[off:]+q[off:]+v[off:])
 z=bytearray(v);changed=skipped=0
 for i in range(n):
  a=8+i*rs;b=a+rs
  if j[a:b]==q[a:b]:
   if v[a:b]!=e[a:b]:z[a:b]=e[a:b];changed+=1
  elif j[a:b]!=e[a:b] and v[a:b]!=e[a:b]:skipped+=1
 return bytes(z),changed,skipped
def main():
 if len(sys.argv)!=6:raise SystemExit('sync.py ORIGINAL.iso A09D.iso DLC_ORIGINALES DLC_P21 DESTINO')
 original,iso,src,p21,dest=map(Path,sys.argv[1:]);assert hash_file(original)=='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55';assert hash_file(iso)=='716d1918cdbbfe3631b6a689c52f4314ea39ed59b36c78f7495bf1461e61a2c0'
 jp=members(dec(iso_start(original))); es=members(dec(iso_start(iso)))
 out=dest/'ULJS00183';out.mkdir(parents=True,exist_ok=True);report=[];uniques={}
 for i in (0,5,9,13,17):
  n=f'DL_JP_{i:02d}.EDAT';o=(src/n).read_bytes();b=(p21/n).read_bytes();verify(o,choose(readjson('manifest.json')['dlc'],i,'last_exclusive')['source_sha256']);verify(b,choose(readjson('compact21_plan.json')['dlc'],i)['after']);orig=members(dec(getstart(o)));s=getstart(b);raw=dec(s);old=members(raw)
  ch={};audit={}
  for k in old:
   j=jp.get(k);e=es.get(k);q=orig.get(k);v=old[k]
   if v==e:continue
   if q==j:
    ch[k]=e;audit[k]='A09D exact common original'
   elif k=='anm0000.dat':
    new,changed,skipped=anmsync(j,e,q,v)
    if changed:ch[k]=new
    audit[k]={'updated_native_blocks':changed,'preserved_nonidentical_blocks':skipped}
   elif k in ['char.dat','magic.dat','charhelp.dat','dungeon.dat','mitem.dat']:
    new,changed,skipped=table_sync(j,e,q,v)
    if changed:ch[k]=new
    audit[k]={'updated_exact_shared_records':changed,'preserved_dlc_records':skipped}
  target=rebuild(raw,ch);out_s=compress(target,s);assert dec(out_s)==target and members(target).keys()==old.keys()
  z=putstart(b,out_s);assert getstart(z)==out_s
  for k,(p,x,l) in nis(b).items():
   if k!='start_jp.lzs':
    pp,xx,ll=nis(z)[k];assert (p,x,l)==(pp,xx,ll) and b[x:x+l]==z[xx:xx+ll]
  assert members(target)['InProgramTxtDB.dat']==es['InProgramTxtDB.dat']
  uniques[H(o)]=z
  print(n,'=>',len(z),H(z),audit,flush=True)
  report.append({'group_first':i,'original':H(o),'p21':H(b),'output':H(z),'start_sha256':H(out_s),'bytes':len(z),'audit':audit})
 files=[]
 for i in range(18):
  n=f'DL_JP_{i:02d}.EDAT';old=(src/n).read_bytes();z=uniques[H(old)];(out/n).write_bytes(z);files.append({'filename':n,'sha256':H(z),'source_sha256':H(old),'size':len(z)})
 (dest/'MANIFEST.json').write_text(json.dumps({'iso':'716d1918cdbbfe3631b6a689c52f4314ea39ed59b36c78f7495bf1461e61a2c0','groups':report,'files':files},indent=2))
if __name__=='__main__':main()
