#!/usr/bin/env python3
"""Static, read-only audit of A09AJ charhelp preview strings; no patching."""
import argparse,collections,csv,hashlib,mmap,re,struct
from pathlib import Path
def dec(s):
 size,packed=struct.unpack_from("<II",s,4);assert packed==len(s)-4
 m=s[12];o=bytearray();i=16
 while i<len(s):
  x=s[i];i+=1
  if x!=m:o.append(x);continue
  d=s[i];i+=1
  if d==m:o.append(m);continue
  n=s[i];i+=1;d-=d>m;assert 0<d<=len(o) and n>0
  o.extend((o[-d:]*((n+d-1)//d))[:n])
 assert len(o)==size;return bytes(o)
def start(s):
 n=struct.unpack_from("<I",s)[0];h=16+32*n;p=h
 for i in range(n):
  t=16+32*i;end=h+struct.unpack_from("<I",s,t)[0];name=s[t+4:t+32].split(b"\0")[0].decode("ascii");assert p<=end<=len(s);yield name,s[p:end];p=end
 assert p==len(s)
def iso_tree(m):
 def visit(off,size,prefix):
  i=off
  while i<off+size:
   l=m[i]
   if not l:i=(i//2048+1)*2048;continue
   r=m[i:i+l];i+=l;name=r[33:33+r[32]]
   if name in (b'\x00',b'\x01'):continue
   p=prefix+'/'+name.decode().split(';')[0];o=struct.unpack_from('<I',r,2)[0]*2048;n=struct.unpack_from('<I',r,10)[0]
   if r[25]&2:yield from visit(o,n,p)
   else:yield p,(o,n)
 root=m[16*2048+156:16*2048+190]
 return dict(visit(struct.unpack_from('<I',root,2)[0]*2048,struct.unpack_from('<I',root,10)[0],''))
def read_iso(path):
 with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  t=iso_tree(m);o,n=t['/PSP_GAME/USRDIR/START_JP.LZS'];st=dict(start(dec(m[o:o+n])));o,n=t['/PSP_GAME/SYSDIR/EBOOT.BIN'];return st,m[o:o+n],hashlib.sha256(m).hexdigest()
codes={i+0x40:c for i,c in enumerate('áéíóúÁÉÍÓÚñÑüÜäàìùāō')}
codes.update({i+0x54:c for i,c in enumerate('¡¿«»º—·–')})
def decode_es(b):
 out=[];i=0
 while i<len(b):
  if b[i]==0xf0 and i+1<len(b):out.append(codes.get(b[i+1],f'[F0{b[i+1]:02X}]'));i+=2
  elif b[i]<128:out.append(chr(b[i]));i+=1
  else:
   out.append(b[i:i+2].decode('cp932','replace'));i+=2
 return ''.join(out)
def audit(aj,jp,out):
 s,e,h=read_iso(aj);j,_,jh=read_iso(jp)
 assert h=='a50346d8e42047ce6e6812725cbb8a7e17049f4e366d28837be440921997e2c4'
 help=s['charhelp.dat'];orig=j['charhelp.dat'];char=s['char.dat'];charorig=j['char.dat']
 assert len(help)==len(orig)==8+163*152 and len(char)==len(charorig)==8+500*246
 def resolve(raw):
  p=raw.split(b'\0')[0];ma=re.fullmatch(rb'~@(\d+)@~',p)
  if ma:
   slot=int(ma[1]);o=0x18f000+slot*112;b=e[o:o+112];assert b'\0' in b
   return b.split(b'\0')[0],str(slot),hex(o)
  return p,'',''
 names=collections.defaultdict(list)
 for idx in range(500):
  q=char[8+idx*246:8+(idx+1)*246];native=charorig[8+idx*246:8+(idx+1)*246]
  cid=struct.unpack_from('<H',q,76)[0];hid=struct.unpack_from('<H',q,84)[0]
  assert (cid,hid)==struct.unpack_from('<H',native,76)[:1]+struct.unpack_from('<H',native,84)
  name=decode_es(resolve(q[:23])[0]);title=decode_es(resolve(q[23:46])[0])
  names[hid].append((cid,name,title))
 rows=[];seen=set()
 for idx in range(163):
  r=help[8+idx*152:8+(idx+1)*152];p=orig[8+idx*152:8+(idx+1)*152]
  hid=struct.unpack_from('<H',r,150)[0];assert hid==struct.unpack_from('<H',p,150)[0];assert hid not in seen;seen.add(hid)
  n=names.get(hid,[]);display=' / '.join(dict.fromkeys(x[2] or x[1] for x in n if x[2] or x[1]))
  for i in range(3):
   b,slot,off=resolve(r[50*i:50*(i+1)]);t=decode_es(b);length=len(b);risk='ALTO_>=66' if length>=66 else 'REVISAR_57-65' if length>56 else 'DENTRO_<=56'
   rows.append(dict(help_id=hid,help_index=idx,linea=i+1,clases=display,entidades_asociadas=len(n),ids_entidad=','.join(str(x[0]) for x in n),bytes=length,caracteres=len(t),banco=slot,offset_eboot=off,riesgo=risk,texto=t if length>56 or hid==2030 else '',texto_jp_bytes=len(p[50*i:50*(i+1)].split(b'\0')[0])))
 with open(out,'w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
 print('ISO:',h,'JP:',jh,'fichas:',len(seen),'filas:',len(rows),'campos no vacíos:',sum(x['bytes']>0 for x in rows),'entidades enlazadas:',sum(len(v) for k,v in names.items() if k in seen),'entidades sin ficha:',sum(len(v) for k,v in names.items() if k not in seen))
 print('riesgos:',collections.Counter(x['riesgo'] for x in rows),'fichas riesgo:',collections.Counter({k:len({x['help_id'] for x in rows if x['riesgo']==k}) for k in {x['riesgo'] for x in rows}}))
 for x in rows:
  if x['bytes']>56 or x['help_id']==2030:print(x['help_id'],x['linea'],x['bytes'],x['clases'][:75],x['texto'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('aj');p.add_argument('jp');p.add_argument('out');a=p.parse_args();audit(a.aj,a.jp,a.out)
