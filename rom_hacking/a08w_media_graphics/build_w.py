#!/usr/bin/env python3
"""A08W cumulative media/graphics restoration. Requires JP ISO, A08V xdelta, verified MOV00_ES.pmf."""
import sys, pathlib, mmap, hashlib, json, zlib, base64, struct
import numpy as np
from PIL import Image
from build_v import spans, V, dec, start, lzs_replay
p=pathlib.Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def main():
 delta=pathlib.Path(sys.argv[1]).read_bytes()
 assert sha(delta)=='13ed69b26509f3f701682e56b81d8d6cd90c525fafa02e7f04642df1ed60f9f1'
 jf=open(sys.argv[2],'rb');jp=mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ)
 assert sha(jp)=='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
 ss=list(spans(delta));total=ss[-1][0]+ss[-1][1]
 vf=pathlib.Path(sys.argv[3]);vfile=open(vf,'rb');v=mmap.mmap(vfile.fileno(),0,access=mmap.ACCESS_READ)
 assert sha(v)=='e7f41940c59f9bc875b054be626b6251eff24852aaa9e7f5f6d0bed5d7caf4bc'
 assert len(v)==total
 def read(o,n):return v[o:o+n]
 patches=[];report={'preserved_historical':[],'direct':{},'atlases':{}}
 def patch(o,b):patches.append((o,bytes(b)))
 # MOV00 remains at its original LBA and byte length.
 mo=375390208;mn=15771648;m0=read(mo,mn);m1=pathlib.Path(sys.argv[4]).read_bytes()
 assert m0==jp[mo:mo+mn] and len(m0)==len(m1) and m0[:2048]==m1[:2048]
 changed=[];st=None
 for o in range(0,mn,2048):
  if m0[o:o+2048]!=m1[o:o+2048]:
   if st is None:st=o
   changed.append(o//2048)
  elif st is not None:patch(mo+st,m1[st:o]);st=None
 if st is not None:patch(mo+st,m1[st:])
 report['MOV00.PMF']=dict(before=sha(m0),after=sha(m1),n=mn,changed_sectors=len(changed),offset=mo)
 # Historical native deltas must authenticate against the exact original revision.
 recs=json.loads((p/'assets/historical_visual04.json').read_text())['records']
 def historical(r):
  o,n=r['offset'],r['size'];old=jp[o:o+n]
  assert sha(old)==r['sha256_original']
  x=zlib.decompress(base64.b64decode(r['xor_zlib_base64']));assert len(x)==len(old)
  new=bytes(a^b for a,b in zip(old,x));assert sha(new)==r['sha256_modified'];return old,new
 names={'bg301.txp','bg801.txp','bg307.txp','bg515.txp','anm8312.dat'}
 for r in recs:
  k=r['name'];o,n=r['offset'],r['size']
  if k in names:
   old,new=historical(r);assert read(o,n)==old
   patch(o,new);report['direct'][k]=dict(before=sha(old),after=sha(new),offset=o,length=n,changed_bytes=r['changed_bytes'])
  elif k not in ('START_JP.LZS','START_VM_JP.LZS'):
   b=read(o,n);assert sha(b)!=r['sha256_original'],k
   report['preserved_historical'].append(dict(name=k,current_sha256=sha(b),matches_historical=sha(b)==r['sha256_modified']))
 # Merge *only* the missing number.txp into the later START_VM archive.
 rec=next(r for r in recs if r['name']=='START_VM_JP.LZS');old,new=historical(rec)
 oldn=dict(start(dec(old)))['number.txp'];newn=dict(start(dec(new)))['number.txp']
 o=518193152;n=1393210;z=read(o,n);raw=dec(z);original=list(start(raw));pos=16+len(original)*32;target=bytearray(raw)
 for k,b in original:
  if k=='number.txp':
   assert b==oldn and len(b)==len(newn);target[pos:pos+len(b)]=newn
  pos+=len(b)
 zz=lzs_replay(z,bytes(target));assert len(zz)<=1409024
 actual=list(start(dec(zz)));assert all(k==l and (a==b if k!='number.txp' else b==newn) for (k,a),(l,b) in zip(original,actual)) and len(actual)==len(original)
 patch(o,zz);patch(53108,struct.pack('<I',len(zz))+struct.pack('>I',len(zz)))
 report['number.txp']=dict(before=sha(oldn),after=sha(newn),old_archive=n,new_archive=len(zz),unchanged_members=len(actual)-1)
 # Exact palette-index roundtrip; do not change any palette, UV, or animation frame.
 atlases=[(22,256,128,[(580090816,4096,'anm7211.dat')]),(142,256,128,[(585365952,7168,'anm7710.dat')]),(37,128,32,[(580596208,4096,'anm8709.dat b6'),(586875824,4096,'anm8808.dat b2'),(591496816,4096,'anm8609.dat b3'),(599081888,6144,'anm7612.dat b0'),(600867216,6144,'anm7411.dat b7'),(627540976,4096,'anm8908.dat b2')])]
 for aid,w,h,locations in atlases:
  img=np.asarray(Image.open(p/f'assets/Atlas{aid}_ES_nativo.png').convert('RGBA'))
  assert img.shape==(h,w,4);rr=[]
  for o,bank,name in locations:
   b=read(o,w*h);assert b==jp[o:o+w*h]
   pal=np.frombuffer(read(o-bank,1024),np.uint8).reshape(256,4);assert read(o-bank,1024)==jp[o-bank:o-bank+1024]
   idx=np.frombuffer(b,np.uint8).reshape(h//8,w//16,8,16).transpose(0,2,1,3).reshape(h,w)
   current=pal[idx];out=idx.copy();mask=np.any(current!=img,axis=2)
   for col in np.unique(img[mask],axis=0):
    candidates=np.where(np.all(pal==col,axis=1))[0]
    assert len(candidates), (aid,name,col)
    out[mask & np.all(img==col,axis=2)]=candidates[0]
   assert np.array_equal(pal[out],img)
   new=out.reshape(h//8,8,w//16,16).transpose(0,2,1,3).tobytes()
   assert new!=b
   patch(o,new)
   rr.append(dict(name=name,offset=o,changed_pixels=int(mask.sum()),before=sha(b),after=sha(new),palette=sha(pal.tobytes())))
  report['atlases'][str(aid)]=rr
 patches.sort();assert all(o+len(b)<=q for (o,b),(q,c) in zip(patches,patches[1:]))
 # Construct cumulative VCDIFF preserving every unmodified byte of A08V.
 out=bytearray(bytes.fromhex('d6c3c40000'));pi=0;si=0;hs=hashlib.sha256()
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
    assert (data if data is not None else jp[src:src+e-pos])==read(pos,e-pos)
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
 result=pathlib.Path(sys.argv[5]);result.write_bytes(out)
 # Independently reconstruct full ISO with verification against A08V / expected patch ranges.
 check=hashlib.sha256();pos=0
 with open(sys.argv[6],'wb') as f:
  for q,k,dp,sr in spans(out):
   assert q==pos;data=out[dp:dp+k] if dp is not None else jp[sr:sr+k];check.update(data);f.write(data);pos+=k
 assert check.hexdigest()==hs.hexdigest() and pos==total
 with open(sys.argv[6],'rb') as f:
  wiso=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);pos=0
  for o,b in patches:
   assert wiso[pos:o]==v[pos:o] and wiso[o:o+len(b)]==b
   pos=o+len(b)
  assert wiso[pos:]==v[pos:]
 report['output']=dict(sha256=sha(out),target_sha256=hs.hexdigest(),target_bytes=total,patch_bytes=len(out),base=sha(delta))
 report['patches']=[dict(offset=o,length=len(b),sha256=sha(b)) for o,b in patches]
 (p/'report_w.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='patches'},indent=2))
if __name__=='__main__':main()
