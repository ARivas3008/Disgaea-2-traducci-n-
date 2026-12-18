#!/usr/bin/env python3
"""A08U experimental: keyboard legend, exit label, map panels, sort layout.
Only applies to the authenticated cumulative A08T VCDIFF; produces another
complete VCDIFF for the original JP ISO. No original game assets included.
"""
import hashlib,struct,pathlib,sys,json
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
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE="4808c9f80db317752544e68ce1fd8ff73bbf8486933ea953528daf6c21d30851"
E0="b1f06549a14c02d54c87450a23392aeb0d6b0c778bee25638e892c046108d2b3"
OFF=859052032;SIZE=3745216;START=511639552
def width(e,s):
 k=e[0x18a4d0+0x2840:0x18a4d0+0x4840];n=e[0x10e3a4:0x10e4a4]
 w=prev=0;i=0
 while i<len(s):
  x=s[i];i+=1
  if x>=128:
   y=s[i];i+=1
   if x==0xf0 and 0x40<=y<0x5c:idx=y+256;g=y+64
   else:w+=15;prev=0;continue
  else:idx=g=x
  cls=k[idx];advance=(n[g//2]>>((g&1)*4))&15
  pair=(k[512+prev*32+cls//4]>>((cls&3)*2))&3
  w+=advance-pair;prev=cls
 return w
def make_helper(va,e):
 # Tiny MIPS emitter: 3 entry points; save all render args around native width
 # routine. For known map markers use precomputed native widths, zero disk I/O.
 words=[];labels={};fix=[]
 def emit(x):words.append(x)
 def label(n):labels[n]=len(words)
 def I(op,rs,rt,imm):emit(op<<26|rs<<21|rt<<16|(imm&65535))
 def R(rs,rt,rd,sa,fn):emit(rs<<21|rt<<16|rd<<11|sa<<6|fn)
 def li(rt,x):I(9,0,rt,x)
 def addu(rd,rs,rt):R(rs,rt,rd,0,33)
 def sll(rd,rt,sa):R(0,rt,rd,sa,0)
 def br(op,rs,rt,n):fix.append((len(words),n,'branch'));I(op,rs,rt,0)
 def j(n):fix.append((len(words),n,'jump'));emit(2<<26)
 def jal(addr):emit(3<<26|((addr>>2)&0x3ffffff))
 def nop():emit(0)
 def addr(reg,n):fix.append((len(words),n,'addr'));I(15,0,reg,0);I(13,reg,reg,0)
 def copmove(fmt,rt,fs):emit(17<<26|fmt<<21|rt<<16|fs<<11)
 def fop(fmt,ft,fs,fd,func):emit(17<<26|fmt<<21|ft<<16|fs<<11|fd<<6|func)
 label('fit_list');j('common');li(12,213)
 label('fit_detail');j('common');li(12,175)
 label('common')
 I(9,29,29,-64)
 for reg,o in [(31,60),(4,16),(5,20),(6,24),(7,28),(8,32),(9,36),(10,40),(11,44),(12,48)]:I(43,29,reg,o)
 # identify exact ~@NNNN@~ marker, matching known 84 IDs
 I(36,8,13,0);li(14,126);br(5,13,14,'direct');nop()
 I(36,8,13,1);li(14,64);br(5,13,14,'direct');nop()
 li(15,0)
 for pos in range(2,6):
  I(36,8,13,pos);I(9,13,13,-48);I(11,13,14,10);br(4,14,0,'direct');nop()
  sll(14,15,3);sll(25,15,1);addu(15,14,25);addu(15,15,13)
 I(36,8,13,6);li(14,64);br(5,13,14,'direct');nop()
 I(36,8,13,7);li(14,126);br(5,13,14,'direct');nop()
 I(9,15,15,-199);I(11,15,14,84);br(4,14,0,'direct');nop()
 addr(14,'table');sll(15,15,1);addu(14,14,15);I(37,14,2,0);j('scale');nop()
 label('direct');addu(4,8,0);jal(0x08912280);nop()
 label('scale');I(35,29,12,48);R(12,2,13,0,43) # sltu t5,t4,v0
 br(4,13,0,'restore');nop()
 copmove(4,12,0);copmove(4,2,2);fop(20,0,0,0,32);fop(20,0,2,2,32);fop(16,2,0,12,3)
 label('restore')
 for reg,o in [(31,60),(4,16),(5,20),(6,24),(7,28),(8,32),(9,36),(10,40),(11,44)]:I(35,29,reg,o)
 emit(2<<26|((0x088a84e0>>2)&0x3ffffff));I(9,29,29,64)
 label('table');table=[width(e,e[0x18f000+i*112:0x18f000+(i+1)*112].split(b'\0')[0]) for i in range(199,283)]
 assert all(0<x<500 for x in table)
 for a,b in zip(table[::2],table[1::2]):emit(a|(b<<16))
 label('confirm');blob=b'\x81\x9bAceptar\x00';blob+=b'\x00'*(-len(blob)%4)
 words.extend(struct.unpack('<'+'I'*(len(blob)//4),blob))
 for i,n,t in fix:
  dest=va+4*labels[n]
  if t=='branch':words[i]|=(labels[n]-i-1)&65535
  elif t=='jump':words[i]|=(dest>>2)&0x3ffffff
  else:words[i]|=dest>>16;words[i+1]|=dest&65535
 return struct.pack('<'+'I'*len(words),*words),{n:va+4*i for n,i in labels.items()},table
def build(b):
 assert sha(b)==BASE
 ss=list(spans(b))
 def get(off,n):
  parts=[]
  for p,k,dp,src in ss:
   lo=max(p,off);hi=min(p+k,off+n)
   if lo<hi:assert dp is not None;parts.append(b[dp+lo-p:dp+hi-p])
  x=b''.join(parts);assert len(x)==n;return x
 e=bytearray(get(OFF,SIZE));assert sha(e)==E0
 old=bytes(e);changes=[]
 def patch(o,word,new,why):
  assert struct.unpack_from('<I',e,o)[0]==word,(hex(o),hex(word),e[o:o+4].hex())
  struct.pack_into('<I',e,o,new);changes.append((hex(o),hex(word),hex(new),why))
 def imm(o,oldv,newv,why):
  w=struct.unpack_from('<I',e,o)[0];assert w&65535==oldv,(hex(o),hex(w),oldv);patch(o,w,(w&0xffff0000)|newv,why)
 # Native keyboard: maintain grid and input settings; widen both nested panels.
 for o,a,z in [(0x1293c0,343,375),(0x129570,337,369),(0x129758,82,96),(0x1297c0,89,96),(0x129804,89,96),(0x12982c,161,169),(0x12986c,186,194),(0x1298ac,186,194),(0x12970c,246,255),(0x1295c0,307,317),(0x129628,321,331),(0x129678,321,331),(0x1296dc,321,331)]:
  imm(o,a,z,'keyboard legend')
 # Sort: left frame 106->154. Right frame moves +48, reduces by 48.
 imm(0x146b38,106,154,'sort criteria');imm(0x146d4c,106,154,'sort optional lower menu')
 for o in [0x1467bc,0x1469ec,0x146afc]:imm(o,135,183,'sort right frame/hit geometry')
 for o in [0x1467c8,0x1469fc,0x146b08]:imm(o,277,229,'sort right frame/hit width')
 imm(0x1467dc,137,185,'sort header');imm(0x1467e8,271,223,'sort header width')
 for o,a in [(0x14689c,291),(0x1468ec,327),(0x14694c,141),(0x146980,327),(0x1469c8,143),(0x146aa0,143),(0x146ac8,143),(0x146a78,151)]:
  imm(o,a,a+48,'sort header, portrait/name/LV row, HP or selection cursor')
 # scrollbar remains at 412, right edge remains 412; shared character row helper unchanged.
 # Map selection: two list modes, both matched with scroll/hit geometry.
 for o,a in [(0x14f5f0,181),(0x14f6a8,181),(0x14fefc,166),(0x14ffbc,166)]:imm(o,a,233,'map list width')
 imm(0x150018,295,266,'map details x')
 for o in [0x10dee4,0x10df04,0x10e028,0x10e048]:imm(o,166,195,'map details background/header')
 for o in [0x10df74,0x10dfb4,0x10dff0,0x10e0b8,0x10e0f8,0x10e138,0x10e174]:imm(o,150,179,'map details data width')
 # Extend existing added LOAD segment in authenticated padding; move phdr.
 po=struct.unpack_from('<I',e,28)[0];ph=bytearray(e[po:po+128]);pt=struct.unpack_from('<8I',ph,96)
 assert pt==(1,0x38a880,0x08d45c00,0,7864,7864,7,16)
 end=pt[1]+pt[4];va=pt[2]+pt[4];assert not any(e[end:po]) and not any(e[po+128:0x38d000])
 helper,labels,table=make_helper(va,old);newend=end+len(helper);newpo=(newend+15)&~15
 assert newpo+128<0x38d000
 e[end:0x38d000]=bytes(0x38d000-end);e[end:newend]=helper
 struct.pack_into('<II',ph,112,newend-pt[1],newend-pt[1]);e[newpo:newpo+128]=ph;struct.pack_into('<I',e,28,newpo)
 # Use explicit native circle glyph + Aceptar in only the keyboard; other confirmations unchanged.
 ptr=labels['confirm'];patch(0x129580,0x0e244856,0x3c020000|(ptr>>16),'keyboard confirm pointer high')
 patch(0x129584,0x24040220,0x34420000|(ptr&65535),'keyboard confirm pointer low')
 for o in [0x14f66c,0x14ff80]:
  patch(o,0x0e22a138,0x0c000000|(labels['fit_list']>>2&0x3ffffff),'fit map list text')
 for o in [0x10df3c,0x10e080]:
  patch(o,0x0e22a138,0x0c000000|(labels['fit_detail']>>2&0x3ffffff),'fit map detail title')
 assert len(e)==len(old) and e[0x38d000:]==old[0x38d000:] and e[0x188f04:end]==old[0x188f04:end]
 out=bytearray(b)
 def put(off,new):
  cover=0
  for p,k,dp,src in ss:
   lo=max(p,off);hi=min(p+k,off+len(new))
   if lo<hi:
    assert dp is not None;out[dp+lo-p:dp+hi-p]=new[lo-off:hi-off];cover+=hi-lo
  assert cover==len(new)
 put(OFF,e)
 # Literal-only LZS record: same 8 bytes, no shifted IDs or archive size.
 x=START+0x40da48;assert get(x,8)==b'Rendirse';put(x,b'Salir   ')
 assert list(spans(out))==ss
 report={'eboot':sha(e),'xdelta':sha(out),'helper_va':hex(va),'helper_size':len(helper),'labels':{k:hex(v) for k,v in labels.items()},'map_widths':table,'changes':changes,'new_phoff':hex(newpo),'max_width':max(table)}
 return bytes(out),bytes(e),report
if __name__=='__main__':
 b=pathlib.Path(sys.argv[1]).read_bytes();o,e,r=build(b);pathlib.Path(sys.argv[2]).write_bytes(o);pathlib.Path(sys.argv[3]).write_bytes(e);print(json.dumps(r,indent=2))
