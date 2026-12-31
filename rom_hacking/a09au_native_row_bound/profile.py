from audit_layout import *
import collections
def norm(t,kind):
 """Decode to canonical mixed bytes preserving opaque two-byte glyphs."""
 out=[];q=0
 while q<len(t):
  x=t[q];q+=1
  if 32<=x<=126 and kind!='inline':out.append(bytes([x]));continue
  if q==len(t):raise ValueError('truncated')
  y=t[q];q+=1
  if x==0xf0 and y in inv:
   c=inv[y];out.append(bytes([ord(c)]) if 32<=ord(c)<=126 else bytes([x,y]))
  elif (x,y) in [(0x81,v) for v in (0x40,0x45,0x56,0x67,0x68,0x7c,0x7e,0x83,0x84,0x8f,0x90,0x94,0x98,0x9b,0xa0,0xa2,0xa8,0xa9,0xf4)]+[(0x87,0x5f),(0x87,0x4b),(0x83,0xd6),(0x83,0xcc),(0x84,0x44),(0x84,0x77)]:
   out.append(bytes([x,y]))
  else:raise ValueError((x,y))
 return tuple(out)
def getrow(m):
 t=m[0][1:-1]
 if t.startswith(b'\x7f\x1a'):
  id=rid(t[2:]);assert 0<=id<COUNT;b=E[BANK+id*128:BANK+(id+1)*128];assert b[:3]==b'\x01\x7f\x1d' and struct.unpack_from('<I',b,124)[0]==0xa09a0000|id
  t=b[3:b.index(0,3)];k='bank'
 elif t.startswith(b'\x7f\x1d'):t=t[2:];k='mixed'
 else:k='inline'
 try:
  a=norm(t,k);return a,k
 except ValueError:return None,'unknown'
def inline(a):return b''.join(bytes([0xf0,codes[chr(x[0])]]) if len(x)==1 else x for x in a)
def mixed(a):return b''.join(a)
def tw(a,k):
 if k=='inline':
  t=inline(a);return sum(15-(struct.unpack_from('<H',T,(0x2360+t[i+1])*2)[0]>>8) if t[i]==0xf0 else 15 for i in range(0,len(t),2))
 return width(E,mixed(a))
def txt(a):
 return ''.join(chr(x[0]) if len(x)==1 else inv.get(x[1],'?') if x[0]==0xf0 else x.decode('cp932','replace') for x in a)
# Native controls that can be replaced by game values, special icon markers and option prefixes.
DYN=set(bytes.fromhex(x) for x in ('8190','8198','8194'))
OPTION=set(bytes.fromhex(x) for x in ('8145','81a8','81a9'))
BLANK=(b' ',b'\x81\x40')
def classify(r,g,rr):
 if any(x is None for x,k in rr):return 'unknown'
 if all(not any(len(v)==1 or v[0]==0xf0 for v in x) for x,k in rr):return 'no_spanish'
 if any(not x or all(v in BLANK for v in x) for x,k in rr):return 'blank'
 if any(any(v in DYN for v in x) for x,k in rr):return 'control'
 if any(x and x[0] in OPTION for x,k in rr):return 'option'
 a,z=g[0].start(),g[-1].end()
 if a>=2 and r[a-2]==0x14 and 1<=r[a-1]<=16:return 'choice'
 if a>=1 and r[a-1]==0x14:return 'choice'
 # avoid reflow labels if they contain explicit line breaks or indentation, e.g. lists.
 if any(x[0] in BLANK or x[-1] in BLANK for x,k in rr):return 'edge_space'
 return 'prose'
def pages(r,g,rows):
 out=[];pg=[]
 for i,(m,(a,k)) in enumerate(zip(g,rows)):
  pg.append((a,k))
  if i==len(g)-1 or r[m.end():g[i+1].start()]==b'\x02':out.append(pg);pg=[]
 return out
def main():
 co=collections.Counter();rows=collections.Counter();samples=collections.defaultdict(list);metrics=collections.Counter();unique=collections.defaultdict(set)
 for p in sorted(Path('scripts').glob('*.dat')):
  for i,(ev,r) in enumerate(records(p.read_bytes())):
   for g in groups(r):
    rr=[getrow(m) for m in g];kind=classify(r,g,rr)
    co[kind]+=1;rows[kind]+=len(g)
    if not any(x is not None for x,k in rr):continue
    if kind!='prose':
     if len(samples[kind])<4:samples[kind].append((p.name,ev,[(txt(x)[:150] if x else None,k) for x,k in rr][:5]))
     continue
    pg=pages(r,g,rr);k=rr[0][1]
    # actual width per row by encoding. Test next-word fitting in current page or between pages
    for (a,ka),(b,kb) in zip(rr,rr[1:]):
     first=b[:b.index(b' ')] if b' ' in b else b;candidate=a+(b' ',)+first
     route='inline' if ka=='inline' else 'mixed'
     if tw(candidate,route)<=340 and len(inline(candidate) if route=='inline' else mixed(candidate))+1<=101:metrics['premature_adjacent']+=1;unique['candidate_records'].add((p.name,i))
    if any(len(q)!=3 for q in pg[:-1]):metrics['partial_nonfinal_page']+=1
    if any(len(q)>3 for q in pg):metrics['overflow_page']+=1
    for q in pg:
     for a,k in q:
      wi=tw(a,k);metrics['over340']+=wi>340;metrics['over320']+=wi>320;metrics['over101']+=len(inline(a) if k=='inline' else mixed(a))+1>101
 print('groups',co,'rows',rows,'metrics',metrics,'unique candidates',len(unique['candidate_records']))
 for k,v in samples.items():print(k,v)
if __name__=='__main__':main()

