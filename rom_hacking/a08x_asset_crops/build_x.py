#!/usr/bin/env python3
"""A08X: repair individually drawn combat sprite rectangles using A08W and JP."""
import sys,json,mmap,struct,pathlib,hashlib
import numpy as np
from build_v import spans,V,dec,start,decode,lzs_replay
P=pathlib.Path(__file__).resolve().parent
SHA=lambda b:hashlib.sha256(b).hexdigest()
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
W='c4e5c4b5e5682e761f63d0a07765b604a386466760565479496a14f869d4b906'
WD='57649f029287e388d6d867e50def59c3f53953610b06bb1a7f51f9d23fe9d279'
def main():
 delta=pathlib.Path(sys.argv[1]).read_bytes();assert SHA(delta)==WD
 jf=open(sys.argv[2],'rb');jp=mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ);assert SHA(jp)==JP
 wf=open(sys.argv[3],'rb');w=mmap.mmap(wf.fileno(),0,access=mmap.ACCESS_READ);assert SHA(w)==W
 ss=list(spans(delta));total=len(w);assert ss[-1][0]+ss[-1][1]==total
 patches=[];report={}
 def patch(o,b):patches.append((o,bytes(b)))
 o=518193152;s=53108;n=struct.unpack_from('<I',w,s)[0];jn=struct.unpack_from('<I',jp,s)[0]
 assert n==1393442 and n==struct.unpack_from('>I',w,s+4)[0]
 src=w[o:o+n];raw=dec(src);members=list(start(raw));jmembers=dict(start(dec(jp[o:o+jn])))
 buf=bytearray(raw);pos=16+len(members)*32
 for name,b in members:
  if name=='sys5.txp':
   assert SHA(b)=='fce0281380628125bae8b0373469fdbb59c2aae8cd243efd6e4fef23b9c2691f'
   orig=jmembers[name];assert SHA(orig)=='dfa415995b4db70010641489d66c137ffed30c4ae17a059aa22292003295be7a'
   # Native 4bpp linear. The two words are identical to approved words; restore their own slots.
   z=bytearray(b);stride=256//2;plane=len(b)-128*stride
   assert orig[:plane]==b[:plane]
   z[plane+36*stride:plane+54*stride]=orig[plane+36*stride:plane+54*stride]
   a,idx,pal=decode(z);old,oi,op=decode(orig);assert np.array_equal(idx[36:54],oi[36:54])
   # Runtime UV rectangles verified from 088d60a8, 088d6140, 088d6190, 088d62cc.
   assert np.count_nonzero(a[36:54,0:120,3])>0 and np.count_nonzero(a[36:54,120:256,3])>0
   assert np.all(a[54:72,104:158,3]==0)
   report[name]=dict(before=SHA(b),after=SHA(z),restored_rows=[36,54],total_uv=[0,36,120,18],combo_uv=[120,36,136,18],damage_uv=[0,54,104,18],attacks_uv=[60,18,196,18],dm_uv=[158,64,44,32])
   buf[pos:pos+len(b)]=z
  elif name=='state2.txp':
   assert SHA(b)=='bd0e3ac955dd7e24fa3c660a6300b5569ed9fa76b0ed7475bdd279458a1c2632'
   # Runtime CLUT 6, first chain word u=261,w=112; previous first visible column u=260 was outside UV.
   a,idx,pal=decode(b,True,pal=6);q=idx.copy()
   assert np.all(q[216:256,370:373]==0)
   crop=q[216:256,260:370].copy()
   q[216:256,260:373]=0;q[216:256,262:372]=crop
   data=q[:,::2]|(q[:,1::2]<<4);data=data.reshape(256//8,8,256//16,16).transpose(0,2,1,3).tobytes()
   z=bytearray(b);z[-len(data):]=data
   im,newidx,newpal=decode(z,True,pal=6)
   assert np.array_equal(q,newidx) and np.array_equal(pal,newpal)
   assert np.array_equal(im[216:256,262:372],a[216:256,260:370])
   assert np.all(newidx[216:256,260:262]==0)
   assert np.array_equal(idx[:216],newidx[:216]) and np.array_equal(idx[216:256,:260],newidx[216:256,:260]) and np.array_equal(idx[216:256,373:],newidx[216:256,373:])
   report[name]=dict(before=SHA(b),after=SHA(z),chain_uv=[261,216,112,40],de_color_uv=[400,216,112,40],runtime_palette=6,shift_px=2,previous_visible_pixels_outside_uv=int(np.count_nonzero(a[216:256,260,3])))
   buf[pos:pos+len(b)]=z
  pos+=len(b)
 zz=lzs_replay(src,bytes(buf));assert len(zz)<=1409024
 actual=list(start(dec(zz)));assert len(actual)==len(members)
 assert [k for (k,a),(l,b) in zip(members,actual) if a!=b]==['state2.txp','sys5.txp']
 assert all(k==l for (k,a),(l,b) in zip(members,actual))
 patch(o,zz);patch(s,struct.pack('<I',len(zz))+struct.pack('>I',len(zz)))
 report['START_VM']=dict(before_size=n,after_size=len(zz),unchanged_members=28,capacity=1409024)
 # Four verified MIPS immediate instructions, preserving calls, branch flow, data, and all other sprites.
 eb=859052032;en=3745216;exe=w[eb:eb+en]
 assert SHA(exe)=='f770710f282e6a90ef2721941a8a0b7d16847e571367e622d52ccd59264724cf'
 changes=[(0x088d6118,0x24060018,0x24060066,'TOTAL screen X 24 -> 102'),
          (0x088d6150,0x240200a0,0x24020068,'DANO crop W 160 -> 104'),
          (0x088d617c,0x24060072,0x24060018,'DANO screen X 114 -> 24'),
          (0x088d6188,0x24090078,0x2409004e,'DANO output W 120 -> 78')]
 e=bytearray(exe);rep=[]
 for va,old,new,why in changes:
  off=va-0x08804000+0x54;assert struct.unpack_from('<I',e,off)[0]==old
  bs=struct.pack('<I',new);e[off:off+4]=bs;patch(eb+off,bs);rep.append(dict(va=hex(va),before=hex(old),after=hex(new),reason=why))
 report['EBOOT']=dict(before=SHA(exe),after=SHA(e),instructions=rep,damage_screen=[24,236,78,24],total_screen=[102,236,90,24],right_edge=192,combo_screen=[26,210,102,24])
 # Rebuild cumulative VCDIFF from original source spans and targeted changes; byte-compare A08W.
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
 (P/'report_x.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
