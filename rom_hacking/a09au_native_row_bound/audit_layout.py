import re,struct,collections,json,sys
from pathlib import Path
import string
from a09f_fit import width
E=Path('EBOOT.BIN').read_bytes();T=Path('fontB.ftd').read_bytes()
BANK=0x392800;COUNT=(len(E)-BANK)//128
R=re.compile(rb'\x01(?:\x7f\x1a[\x20-\x7e]{3}|\x7f\x1d[^\x00\x01-\x1f]+|[^\x00\x01-\x1f]+)\x00')
codes={c:0x5c+i+(0x5c+i>=0x7f) for i,c in enumerate(string.printable[:95]) if 32<=ord(c)<=126};codes.update({c:0x40+i for i,c in enumerate('áéíóúÁÉÍÓÚñÑüÜäàìùāō')});codes.update({c:0x54+i for i,c in enumerate('¡¿«»º—·–')});inv={v:k for k,v in codes.items()};inv.update({0xbc:'【',0xbd:'】',0xbe:'♪'})
def records(b):
 n,m=struct.unpack_from('<II',b);assert n==m;h=8+32*n
 oo=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(n)]+[len(b)-h];assert 0<=oo[0]<=oo[-1] and all(a<=z for a,z in zip(oo,oo[1:]))
 return [(struct.unpack_from('<I',b,8+i*32+4)[0],b[h+a:h+z]) for i,(a,z) in enumerate(zip(oo,oo[1:]))]
def rid(t):return sum((c-32)*95**(2-i) for i,c in enumerate(t))
def tokens(t,ascii_ok=True):
 out=[];i=0
 while i<len(t):
  x=t[i];i+=1
  if 32<=x<=126 and ascii_ok:out.append(chr(x));continue
  if i>=len(t):raise ValueError('end')
  y=t[i];i+=1
  if x==0xf0 and y in inv:out.append(inv[y]);continue
  if (x,y)==(0x81,0x40):out.append('　');continue
  if (x,y)==(0x81,0x94):out.append('＃');continue
  raise ValueError((x,y))
 return ''.join(out)
def row(m):
 t=m[0][1:-1];kind='native'
 if t[:2]==b'\x7f\x1a':
  id=rid(t[2:]);assert 0<=id<COUNT;b=E[BANK+id*128:BANK+(id+1)*128];assert b[:3]==b'\x01\x7f\x1d' and struct.unpack_from('<I',b,124)[0]==0xa09a0000|id
  t=b[3:b.index(0,3)];kind='bank'
 elif t[:2]==b'\x7f\x1d':t=t[2:];kind='mixed'
 else:
  if not t.startswith(b'\xf0'):return None,'other'
  kind='inline'
 try:return tokens(t,kind!='inline'),kind
 except ValueError:return None,kind+'_unsupported'
def groups(r):
 g=[]
 for x in R.finditer(r):
  if g and r[g[-1].end():x.start()] not in (b'',b'\x02'):yield g;g=[]
  g.append(x)
 if g:yield g
def pack_mixed(s):return b''.join(bytes([ord(c)]) if 32<=ord(c)<=126 else (bytes([0xf0,codes[c]]) if c in codes else { '【':b'\xf0\xbc','】':b'\xf0\xbd','♪':b'\xf0\xbe','　':b'\x81\x40','＃':b'\x81\x94'}[c]) for c in s)
def pack_inline(s):return b''.join(bytes([0xf0,codes[c]]) if c in codes else {'【':b'\xf0\xbc','】':b'\xf0\xbd','♪':b'\xf0\xbe','　':b'\x81\x40','＃':b'\x81\x94'}[c] for c in s)
def w(s,k):
 if k=='inline':
  t=pack_inline(s);return sum(15-(struct.unpack_from('<H',T,(0x2360+t[i+1])*2)[0]>>8) if t[i]==0xf0 else 15 for i in range(0,len(t),2))
 return width(E,pack_mixed(s))
def audit():
 stats=collections.Counter();gstats=collections.Counter();susp=collections.Counter();samples=collections.defaultdict(list);lengths=collections.Counter();span_width=collections.defaultdict(list)
 for p in sorted(Path('scripts').glob('*.dat')):
  lstat=collections.Counter()
  for idx,(ev,r) in enumerate(records(p.read_bytes())):
   for g in groups(r):
    rows=[row(m) for m in g];ks=tuple(k for _,k in rows);stats.update(ks);lstat.update(ks)
    if not any(s is not None for s,k in rows):continue
    kind='all_known' if all(s is not None for s,k in rows) else 'mixed_unknown';gstats[kind]+=1
    gstats[(kind,len(g))]+=1
    if kind!='all_known':
     if len(samples[kind])<6:samples[kind].append((p.name,ev,ks,[m[0].hex()[:80] for m in g]))
     continue
    a,z=g[0].start(),g[-1].end();pre=r[max(0,a-12):a];post=r[z:z+12]
    pages=[];pg=[]
    for i,(m,(s,k)) in enumerate(zip(g,rows)):
     pg.append((s,k));span_width[k].append(w(s,k));lengths[k]+=1
     if i==len(g)-1 or r[m.end():g[i+1].start()]==b'\x02':pages.append(pg);pg=[]
    # pre/post categorical control evidence. Actual user text isn't logged at repo.
    susp[(pre[-1:].hex(),post[:1].hex(),len(g)>1)]+=1
    if len(samples['examples'])<5 and len(g)>3:samples['examples'].append((p.name,ev,pre.hex(),post.hex(),[[x[0] for x in pg] for pg in pages]))
    if len(pages)>1 and any(len(pg)<3 for pg in pages[:-1]):gstats['nonfinal_short_page']+=1
    if any(len(pg)>3 for pg in pages):gstats['over3']+=1
    if any(w(s,k)>340 for pg in pages for s,k in pg):gstats['over340']+=1
    if any(w(s,k)>320 for pg in pages for s,k in pg):gstats['over320']+=1
    if len(samples['choice'])<8 and (pre[-2:-1]==b'\x14' or post[:1]==b'\x14'):samples['choice'].append((p.name,ev,pre.hex(),post.hex(),[[x[0] for x in pg] for pg in pages]))
  print(p.name,dict(lstat))
 print('stats',stats);print('gstats',gstats);print('widths',[(k,len(x),min(x),max(x)) for k,x in span_width.items()]);print('control summary',susp.most_common(35));print('samples',json.dumps(samples,ensure_ascii=False,indent=2))
if __name__=='__main__':audit()

