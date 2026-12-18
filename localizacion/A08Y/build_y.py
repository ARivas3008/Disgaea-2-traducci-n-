#!/usr/bin/env python3
"""A08Y experimental cumulative VCDIFF. Inputs: A08X delta, original JP ISO, decoded A08X ISO, output delta and output ISO."""
import sys,json,mmap,pathlib,hashlib
from vcdiff import spans,V
P=pathlib.Path(__file__).resolve().parent
SHA=lambda b:hashlib.sha256(b).hexdigest()
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
X='998343f9c520a4147764d040d25510e014360f9d0e44c120943b5ce93e18a721'
XD='7a844624cbe3ce889749e4d101fc4043d8382985f44db6b841ee61d7d9921254'
def main():
 delta=pathlib.Path(sys.argv[1]).read_bytes();assert SHA(delta)==XD
 jf=open(sys.argv[2],'rb');jp=mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ);assert SHA(jp)==JP
 wf=open(sys.argv[3],'rb');w=mmap.mmap(wf.fileno(),0,access=mmap.ACCESS_READ);assert SHA(w)==X
 ss=list(spans(delta));total=len(w);assert ss[-1][0]+ss[-1][1]==total
 inv=json.loads((P/'inventory.json').read_text())['jp']
 patches=[];report={'pmf':[],'atlas':[]}
 for f in sorted((P/'pmf').glob('*_ES.PMF')):
  name=f.name.replace('_ES','');path=next(k for k in inv if k.endswith('/'+name))
  o,n,_=inv[path];old=w[o:o+n];new=f.read_bytes()
  assert len(new)==n and old==jp[o:o+n] and new[:2048]==old[:2048]
  changed=0
  for i in range(2048,n,2048):
   if new[i:i+2048]!=old[i:i+2048]:
    patches.append((o+i,new[i:i+2048]));changed+=1
  report['pmf'].append(dict(name=name,offset=o,bytes=n,changed_sectors=changed,before=SHA(old),after=SHA(new)))
 assert len(report['pmf'])==8
 for family,key,tag in [('geography','locations','geo'),('other','atlases','other'),('news','atlases','news'),('presenters','atlases','presenter')]:
  for a in json.loads((P/(family+'_report.json')).read_text())[key]:
   for o in a.get('duplicates',[a['offset']]):
    b=(P/f'{tag}_{o}.bin').read_bytes()
    assert SHA(w[o:o+len(b)])==a['before'] and SHA(b)==a['after']
    patches.append((o,b));report['atlas'].append(dict(family=family,id=a.get('asset',a.get('id')),offset=o,bytes=len(b),before=a['before'],after=a['after']))
 report['preserved_mov00']=SHA(w[inv['/PSP_GAME/USRDIR/MOV00.PMF'][0]:sum(inv['/PSP_GAME/USRDIR/MOV00.PMF'][:2])])
 report['patch_ranges']=len(patches)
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
 (P/'report_y.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
