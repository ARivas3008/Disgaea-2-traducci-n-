from pathlib import Path
import struct,re,collections,sys,string,hashlib
from native_b import nis,start,dec
from fit import width
E=Path('work/extracted/A09AL/EBOOT.BIN').read_bytes();F=Path('work/extracted/A09AL/START_JP/fontB.fnt').read_bytes();T=Path('work/extracted/A09AL/START_JP/fontB.ftd').read_bytes();codes={c:0x5c+i+(0x5c+i>=0x7f) for i,c in enumerate(string.printable[:95]) if 32<=ord(c)<=126};codes.update({c:0x40+i for i,c in enumerate('áéíóúÁÉÍÓÚñÑüÜäàìùāō')});codes.update({c:0x54+i for i,c in enumerate('¡¿«»º—·–')});inv={v:k for k,v in codes.items()}
ROW=re.compile(rb'\x01(?:\x7f\x1a[\x20-\x7e]{3}|\x7f\x1d[^\x00\x01-\x1f]+|[^\x00\x01-\x1f]+)\x00')
def records(b):
 n=struct.unpack_from('<I',b)[0];base=8+n*32;oo=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(n)]+[len(b)-base];return [(struct.unpack_from('<I',b,8+i*32+4)[0],b[base+a:base+z]) for i,(a,z) in enumerate(zip(oo,oo[1:]))]
def inline(t):
 out=bytearray();i=0
 while i<len(t):
  if t[i]<128:out.extend((0xf0,codes[chr(t[i])])) ;i+=1
  elif (t[i]==0xf0 and t[i+1] in (*inv,0xbc,0xbd,0xbe)) or t[i:i+2] in (b'\x81\x94',b'\x81\x40'):out.extend(t[i:i+2]);i+=2
  else:raise ValueError(t)
 return bytes(out)
def data(t):
 if t[:2]==b'\x7f\x1a':
  j=sum((c-32)*95**(2-k) for k,c in enumerate(t[2:]));p=0x392800+j*128;assert E[p:p+3]==b'\x01\x7f\x1d';return inline(E[p+3:p+128].split(b'\0')[0]),j
 if t[:2]==b'\x7f\x1d':return inline(t[2:]),None
 if len(t)%2==0 and all((t[i]==0xf0 and t[i+1] in (*inv,0xbc,0xbd,0xbe)) or t[i:i+2] in (b'\x81\x94',b'\x81\x40') for i in range(0,len(t),2)):return t,None
 raise ValueError(t)
def wid(t):return sum(15-(struct.unpack_from('<H',T,(0x2360+t[i+1])*2)[0]>>8) if t[i]==0xf0 else 15 for i in range(0,len(t),2))
def txt(t):return ''.join(inv.get(c,'?') for c in t[1::2])
def fits(t):return len(t)<=110 and wid(t)<=320

def fix(b):
 rr=records(b);n=len(rr);h=8+32*n;head=bytearray(b[:h]);body=bytearray();st=collections.Counter();examples=[]
 for i,(ev,r) in enumerate(rr):
  struct.pack_into('<I',head,8+i*32,len(body));
  if not(2600000<=ev<2700000):body+=r;continue
  st['events']+=1;rs=list(ROW.finditer(r));j=pos=0;new=bytearray()
  while j<len(rs):
   k=j+1
   while k<len(rs) and r[rs[k-1].end():rs[k].start()] in (b'',b'\x02'):k+=1
   a,z=rs[j].start(),rs[k-1].end();rows=rs[j:k];j=k
   if not any(x[0][1:3] in (b'\x7f\x1a',b'\x7f\x1d') for x in rows):continue
   try:ls=[data(x[0][1:-1]) for x in rows]
   except Exception as er:print('SKIP',ev,repr(er));st['skips']+=1;continue
   # Keep original page boundaries when possible, but prevent overflow by reflowing page's full words.
   pages=[];pg=[]
   for ii,(m,(t,idx)) in enumerate(zip(rows,ls)):
    pg.append(t)
    if ii==len(rows)-1 or r[m.end():rows[ii+1].start()]==b'\x02':pages.append(pg);pg=[]
   # Reflow the entire uninterrupted speech when any row is out of bounds.
   # Page separators are pagination only; all other opcodes remain verbatim.
   if all(len(p)<=3 and all(fits(t) for t in p) for p in pages):after=pages
   else:
    sp=b'\xf0\xbb';ptext=sp.join(t for p in pages for t in p);words=ptext.split(sp);lines=[];cur=b''
    for w in words:
     if not w:continue
     if not fits(w):raise ValueError(('word',ev,w))
     q=cur+sp+w if cur else w
     if fits(q):cur=q
     else:lines.append(cur);cur=w
    if cur:lines.append(cur)
    assert sp.join(lines)==ptext
    after=[lines[i:i+3] for i in range(0,len(lines),3)]
   replacement=b'\x02'.join(b''.join(b'\x01'+t+b'\x00' for t in page) for page in after)
   new+=r[pos:a]+replacement;pos=z;st['groups']+=1;st['marker_rows']+=sum(ix is not None for t,ix in ls);st['rows']+=sum(map(len,after));st['extra_pages']+=len(after)-len(pages)
   st['max_width']=max(st['max_width'],*(wid(t) for p in after for t in p));st['max_bytes']=max(st['max_bytes'],*(len(t) for p in after for t in p))
   if ev in (2614001,2679001,2679011,2679021):examples.append((ev,[txt(t) for t,ix in ls],[[txt(t) for t in p] for p in after]))
  new+=r[pos:];body+=new
 out=bytes(head+body);assert len(records(out))==len(rr)
 assert all((a==c and (a//100000==26 or b==d)) for (a,b),(c,d) in zip(rr,records(out)))
 return out,dict(st),examples
if __name__=='__main__':
 r=Path('work/extracted/A09AL/START_JP/talk00.dat').read_bytes();q,s,ex=fix(r);print('ISO',len(r),len(q),s,ex)
 for i in [0,5,9,13,17]:
  b=Path(f'work/dlc_ag/DL_JP_{i:02}.EDAT').read_bytes();r=dict(start(dec(dict(nis(b))['start_jp.lzs'])))['talk00.dat'];q,s,ex=fix(r);print(i,len(r),len(q),s)
