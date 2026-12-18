#!/usr/bin/env python3
"""A08V: integrate the user-provided manual textures, preserving native slots/palettes.
Inputs: A08U cumulative delta, original JP ISO and approved assets.
No original textures or game assets are included in the source package."""
import sys,struct,pathlib,hashlib,json,mmap,re,base64,io
from PIL import Image
import numpy as np
import struct,hashlib,pathlib
def var(d,i):
 x=0
 while True:
  v=d[i];i+=1;x=(x<<7)|(v&127)
  if v<128:return x,i
def spans(d):
 assert d[:5]==bytes.fromhex('d6c3c40000')
 i=5;p=0
 while i<len(d):
  flag=d[i];i+=1;assert flag in (0,1),flag
  if flag:sn,i=var(d,i);sp,i=var(d,i)
  else:sn=sp=0
  dn,i=var(d,i);end=i+dn
  tn,i=var(d,i);assert d[i]==0;i+=1
  a,i=var(d,i);b,i=var(d,i);c,i=var(d,i)
  dp=i;ip=i+a;ap=ip+b;ie=ap;assert ap+c==end
  q=p
  while ip<ie:
   op=d[ip];ip+=1
   if op==1 or 2<=op<=18:
    if op==1:n,ip=var(d,ip)
    else:n=op-1
    yield q,n,dp,None;dp+=n
   elif op==19 or 20<=op<=34:
    if op==19:n,ip=var(d,ip)
    else:n=op-16
    adr,ap2=var(d,ap);ap=ap2
    assert adr+n<=sn
    yield q,n,None,sp+adr
   else:raise ValueError((op,hex(ip),q))
   q+=n
  assert q==p+tn and dp==i+a and ap==end,(q,p,tn,dp,i+a,ap,end)
  p=q;i=end

def dec(s):
 size,packed=struct.unpack_from('<II',s,4);assert packed==len(s)-4
 m=s[12];o=bytearray();i=16
 while i<len(s):
  x=s[i];i+=1
  if x!=m:o.append(x);continue
  dd=s[i];i+=1
  if dd==m:o.append(m);continue
  n=s[i];i+=1
  if dd>m:dd-=1
  assert 0<dd<=len(o) and n>0
  o.extend((o[-dd:]*((n+dd-1)//dd))[:n])
 assert len(o)==size;return bytes(o)
def start(s):
 n=struct.unpack_from('<I',s)[0];h=16+32*n;p=h
 for i in range(n):
  t=16+32*i;end=h+struct.unpack_from('<I',s,t)[0];name=s[t+4:t+32].split(b'\0')[0].decode('ascii');assert p<=end<=len(s);yield name,s[p:end];p=end
 assert p==len(s)
def nis(s):
 n=struct.unpack_from('<I',s,12)[0];assert 16+44*n<=len(s)
 for i in range(n):
  t=16+44*i;name=s[t:t+32].split(b'\0')[0].decode('ascii');off,size=struct.unpack_from('<II',s,t+32);assert off+size<=len(s);yield name,s[off:off+size]

def decode(b,sw=False,rev=False,pal=0):
 w,h,k=struct.unpack_from('<HHH',b);nb=4 if k==16 else 8
 n=w*h*nb//8;raw=np.frombuffer(b[-n:],dtype=np.uint8)
 if sw and w*nb//8%16==0 and h%8==0:raw=raw.reshape(h//8,w*nb//8//16,8,16).transpose(0,2,1,3).reshape(-1)
 if nb==4:
  q=np.empty(w*h,np.uint8);q[0::2]=raw&15;q[1::2]=raw>>4
  if rev:q=q.reshape(-1,2)[:,::-1].reshape(-1)
 else:q=raw
 cols=np.frombuffer(b[16+pal*k*4:16+(pal+1)*k*4],np.uint8).reshape(k,4)
 return cols[q].reshape(h,w,4),q.reshape(h,w),cols

p=pathlib.Path(__file__).resolve().parent
sha=lambda x:hashlib.sha256(x).hexdigest()
def V(x):
 r=[x&127];x>>=7
 while x:r.append((x&127)|128);x>>=7
 return bytes(r[::-1])
def bbox(a):
 yy,xx=np.where(a[:,:,3]>0)
 return (int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1))
def resized(img,w,h):
 return np.asarray(Image.fromarray(img).resize((w,h),Image.Resampling.NEAREST))
def load(n):
 manifest=json.loads((p/'approved_assets.json').read_text())
 a=manifest[n];raw=base64.b64decode(a['base64'])
 assert sha(raw)==a['sha256']
 return np.asarray(Image.open(io.BytesIO(raw)).convert('RGBA')).copy()
def encode(b,a,sw=False,newpal=False):
 old,q,cols=decode(b,sw);k=len(cols);h,w=q.shape
 assert a.shape==old.shape
 aa=a.copy();aa[aa[:,:,3]==0]=0
 flat=aa.reshape(-1,4);uniq,inv=np.unique(flat,axis=0,return_inverse=True)
 if newpal:
  assert len(uniq)<=k
  cc=cols.copy();cc[:len(uniq)]=uniq;cols=cc
 # nearest in RGBA with transparency explicit, preserve equal old palette index
 d=uniq[:,None,:].astype(np.int32)-cols[None,:,:].astype(np.int32)
 dist=(d*d*np.array([1,1,1,4])).sum(2)
 dist[uniq[:,3]==0,:]=np.where(cols[:,3]==0,0,10**9)
 dist[uniq[:,3]>0,:]+=np.where(cols[:,3]==0,10**9,0)
 choice=dist.argmin(1);idx=choice[inv].reshape(h,w).astype(np.uint8)
 same=np.all(cols[q]==aa,axis=2);idx[same]=q[same]
 if k==16:
  z=idx[:,::2]|(idx[:,1::2]<<4)
 else:z=idx
 if sw:z=z.reshape(h//8,8,z.shape[1]//16,16).transpose(0,2,1,3)
 out=bytearray(b);out[-z.size:]=z.tobytes()
 if newpal:out[16:16+4*k]=cols.tobytes()
 actual,_,_=decode(out,sw)
 assert actual.shape==a.shape
 diff=~(np.all(actual==aa,axis=2)|((actual[:,:,3]==0)&(aa[:,:,3]==0)))
 return bytes(out),dict(non_exact_visible_pixels=int(diff.sum()),changed_visible_pixels=int((~(np.all(old==actual,axis=2)|((old[:,:,3]==0)&(actual[:,:,3]==0)))).sum()),texture_bytes=len(b),native_palette_preserved=not newpal,palette_colors=k,source_colors=len(uniq))
def recut_sys5(b):
 old,_,_=decode(b);a=load('p004_sys5.png');out=old.copy()
 # First three rows: same native bands. Digits and dm stay unchanged.
 out[0:54]=a[0:54];out[54:96]=0
 # Approved DAÑO is below its original DAMAGE slot; move from own crop to native slot.
 crop=a[68:94,98:197];x,y,X,Y=bbox(crop);crop=crop[y:Y,x:X]
 # width 99, scaled vertically to fit native 18 px; retain proportions as closely as possible.
 out[54:72,4:4+crop.shape[1]]=resized(crop,crop.shape[1],18)
 # turno: original turn slot, preserve original footprint so no neighboring dm clipping
 crop=a[54:77,0:98];x,y,X,Y=bbox(crop);crop=crop[y:Y,x:X]
 out[73:95,1:78]=resized(crop,77,22)
 out[64:96,158:202]=old[64:96,158:202] # dm is identical approved graphic; keep original slot/pixels
 out[96:]=a[96:]
 return out
def recut_state(b):
 old,_,_=decode(b,True);a=load('p006_state2.png')
 # approved labels are palette-exact; preserve chain slots and all non-chain areas.
 chain=load('cadena corregida.png')
 a[216:,256:]=old[216:,256:];a[216:,256:]=0
 # Two independently sampled native regions, original COLOR and CHAIN.
 # Fit the three Spanish words into the two original regions; no animation changes.
 for src,rect in [((27,3,453,111),(260,219,370,255)),((471,3,954,111),(407,219,511,255))]:
  x,y,X,Y=src;u,v,U,W=rect;crop=chain[y:Y,x:X]
  # native 36px height, fit widths without extending UV; adapt to same 27px height
  ww=U-u;hh=27
  a[v+(W-v-hh)//2:v+(W-v-hh)//2+hh,u:U]=resized(crop,ww,hh)
 return a
def lzs_replay(s,target):
 # Replay identical original tokens; when not applicable, encode just that token's span
 # as literals or local matching backrefs. Preserve format / max distance / marker.
 orig=dec(s);assert len(orig)==len(target)
 m=s[12];out=bytearray(s[:16]);i=16;pos=0
 def lit(x):out.append(x);out.extend(bytes([m]) if x==m else b'')
 def fallback(p,n):
  end=p+n
  while p<end:
   best=0;bd=0
   if end-p>=4:
    needle=target[p:p+3];q=target.rfind(needle,max(0,p-254),p)
    while q>=max(0,p-254) and q!=-1:
     d=p-q;nn=3
     while nn<min(end-p,255) and target[p+nn]==target[p+nn-d]:nn+=1
     if nn>best:best=nn;bd=d
     if nn==min(end-p,255):break
     q=target.rfind(needle,max(0,p-254),q)
   if best>=4:
    out.extend((m,bd+(bd>=m),best));p+=best
   else:lit(target[p]);p+=1
 while i<len(s):
  st=i;x=s[i];i+=1
  if x!=m:n=1;ok=target[pos]==x
  else:
   d=s[i];i+=1
   if d==m:n=1;ok=target[pos]==m
   else:
    n=s[i];i+=1;d-=d>m
    ok=target[pos:pos+n]==(target[pos-d:pos]*((n+d-1)//d))[:n]
  if ok:out.extend(s[st:i])
  else:fallback(pos,n)
  pos+=n
 assert pos==len(target)
 struct.pack_into('<I',out,8,len(out)-4)
 assert dec(out)==target
 return bytes(out)
def main():
 delta=pathlib.Path(sys.argv[1]).read_bytes();assert sha(delta)=='e523d87137dc7f58e854d4dbcfde70aee072ab33e3140a20eb34e0454ce9db42'
 jf=open(sys.argv[2],'rb');jp=mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ);assert sha(jp)=='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
 ss=list(spans(delta))
 def read(o,n):
  out=bytearray()
  for q,k,dp,sr in ss:
   a=max(q,o);b=min(q+k,o+n)
   if a<b:out.extend(delta[dp+a-q:dp+b-q] if dp is not None else jp[sr+a-q:sr+b-q])
   if q+k>=o+n:break
  assert len(out)==n;return bytes(out)
 patches=[];report={}
 def patch(o,b):patches.append((o,bytes(b)))
 for name,o,n,sz,cap,targets in [
  ('START',511639552,4877879,52920,5013504,{'sys2.txp':('p003_sys2.png',False)}),
  ('START_VM',518193152,1391448,53108,1409024,{'sys5.txp':('p004_sys5.png',False),'item.txp':('p007_item.png',True),'state2.txp':('p006_state2.png',True)})]:
  z=read(o,n);raw=dec(z);buf=bytearray(raw);pos=16+32*struct.unpack_from('<I',raw)[0]
  for k,b in start(raw):
   if k in targets:
    fn,sw=targets[k]
    a=recut_sys5(b) if k=='sys5.txp' else recut_state(b) if k=='state2.txp' else load(fn)
    b2,rep=encode(b,a,sw);rep.update(asset=fn,before=sha(b),after=sha(b2),archive=name)
    report[k]=rep;buf[pos:pos+len(b)]=b2
    actual=decode(b2,sw)[0];Image.fromarray(actual).save(p/(k+'.integrated.png'))
   pos+=len(b)
  zz=lzs_replay(z,bytes(buf));assert len(zz)<=cap,(name,len(zz),cap)
  assert [(k,len(b)) for k,b in start(raw)]==[(k,len(b)) for k,b in start(dec(zz))]
  assert all(a==b for (k,a),(l,b) in zip(start(raw),start(dec(zz))) if k not in targets)
  patch(o,zz);patch(sz,struct.pack('<I',len(zz))+struct.pack('>I',len(zz)))
  report[name]=dict(old_bytes=n,new_bytes=len(zz),capacity=cap)
 # Full-screen intro texture in NISPACK, use exact approved WebP pixel colors.
 txo,txn=519602176,13589200;tx=read(txo,txn)
 for i in range(struct.unpack_from('<I',tx,12)[0]):
  t=16+44*i;k=tx[t:t+32].split(b'\0')[0].decode('ascii');off,n=struct.unpack_from('<II',tx,t+32)
  if k=='bg001.txp':
   b=tx[off:off+n];b2,rep=encode(b,load('p008_bg001(1).webp'),False,True)
   patch(txo+off,b2);report[k]=dict(rep,asset='p008_bg001(1).webp',before=sha(b),after=sha(b2))
   Image.fromarray(decode(b2)[0]).save(p/(k+'.integrated.png'));break
 else:raise ValueError('bg001 missing')
 patches.sort();assert all(o+len(b)<=q for (o,b),(q,c) in zip(patches,patches[1:]))
 # Rebuild VCDIFF with source COPY and ADD spans, preserving all other bytes.
 # Each authenticated source span split at replacement boundaries.
 total=ss[-1][0]+ss[-1][1];out=bytearray(bytes.fromhex('d6c3c40000'));pi=0;si=0;hs=hashlib.sha256()
 for base in range(0,total,4*1024*1024):
  end=min(total,base+4*1024*1024);pos=base;parts=[]
  while pos<end:
   while pi<len(patches) and patches[pi][0]+len(patches[pi][1])<=pos:pi+=1
   while si<len(ss) and ss[si][0]+ss[si][1]<=pos:si+=1
   q,k,dp,sr=ss[si];assert q<=pos<q+k
   if pi<len(patches) and patches[pi][0]<=pos:
    po,pb=patches[pi];e=min(end,po+len(pb));data=pb[pos-po:e-po];src=None
   else:
    e=min(end,q+k,patches[pi][0] if pi<len(patches) else total)
    src=sr+pos-q if sr is not None else None;data=delta[dp+pos-q:dp+e-q] if dp is not None else None
   ln=e-pos;assert ln>0;hs.update(data if data is not None else jp[src:src+ln])
   if parts and parts[-1][0] is None and src is None:parts[-1]=(None,parts[-1][1]+ln,parts[-1][2]+data)
   elif parts and src is not None and parts[-1][0] is not None and parts[-1][0]+parts[-1][1]==src:parts[-1]=(parts[-1][0],parts[-1][1]+ln,None)
   else:parts.append((src,ln,data))
   pos=e
  copy=[(s,n) for s,n,d in parts if s is not None]
  sp=min((s for s,n in copy),default=0);sn=max((s+n for s,n in copy),default=0)-sp
  dat=bytearray();ins=bytearray();adr=bytearray()
  for s,n,d in parts:
   if s is None:dat.extend(d);ins.extend(b'\x01'+V(n))
   else:ins.extend(b'\x13'+V(n));adr.extend(V(s-sp))
  body=V(end-base)+b'\0'+V(len(dat))+V(len(ins))+V(len(adr))+dat+ins+adr
  out.extend((b'\x01'+V(sn)+V(sp) if copy else b'\0')+V(len(body))+body)
 result=pathlib.Path(sys.argv[3]);result.write_bytes(out)
 # Independently reconstruct and verify the new delta and each replacement.
 check=hashlib.sha256();pos=0
 for q,k,dp,sr in spans(out):
  assert q==pos;data=out[dp:dp+k] if dp is not None else jp[sr:sr+k];check.update(data);pos+=k
 assert check.hexdigest()==hs.hexdigest() and pos==total
 report['output']=dict(sha256=sha(out),target_sha256=hs.hexdigest(),target_bytes=total,patch_bytes=len(out),base=sha(delta))
 report['patches']=[dict(offset=o,length=len(b),sha256=sha(b)) for o,b in patches]
 (p/'report_v.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
