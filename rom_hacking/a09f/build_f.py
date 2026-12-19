#!/usr/bin/env python3
"""A09F: cumulative preventive layout correction of A09E, from authentic JP source."""
import sys,hashlib,json,mmap,pathlib
from vcdiff import spans,V
P=pathlib.Path(__file__).resolve().parent
SHA=lambda b:hashlib.sha256(b).hexdigest()
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
Y='1535d53ca0e92077210b4b7b9596c5d75b08d5f098697d66b0aef37b74143bc1'
YD='5b5519758ee3eef2d4fa5e7ada1ed5297f25e5f3adeff1fad35a9b0f82de442d'
def main():
 delta=pathlib.Path(sys.argv[1]).read_bytes();assert SHA(delta)==YD
 jf=open(sys.argv[2],'rb');jp=mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ);assert SHA(jp)==JP
 wf=open(sys.argv[3],'rb');w=mmap.mmap(wf.fileno(),0,access=mmap.ACCESS_READ);assert SHA(w)==Y
 ss=list(spans(delta));total=len(w);assert ss[-1][0]+ss[-1][1]==total
 patches=[(o,(P/f).read_bytes()) for o,f in json.loads((P/'patches.json').read_text())]
 report=dict(edits=json.loads((P/'edits.json').read_text()),patches=[dict(offset=o,length=len(b),before=SHA(w[o:o+len(b)]),after=SHA(b)) for o,b in patches])
 patches.sort();assert all(o+len(b)<=q for (o,b),(q,c) in zip(patches,patches[1:]))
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
    assert (data if data is not None else jp[src:src+e-pos])==w[pos:e]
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
 dest=pathlib.Path(sys.argv[4]);dest.write_bytes(out)
 h=hashlib.sha256();pos=0
 with open(sys.argv[5],'wb') as f:
  for q,k,dp,sr in spans(out):
   assert q==pos;data=out[dp:dp+k] if dp is not None else jp[sr:sr+k];h.update(data);f.write(data);pos+=k
 assert h.hexdigest()==hs.hexdigest() and pos==total
 with open(sys.argv[5],'rb') as f:
  x=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);pos=0
  for o,b in patches:
   assert x[pos:o]==w[pos:o] and x[o:o+len(b)]==b;pos=o+len(b)
  assert x[pos:]==w[pos:]
 report['output']=dict(sha256=SHA(out),target_sha256=hs.hexdigest(),target_bytes=total,patch_bytes=len(out),base=SHA(delta))
 (P/'report_f.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
