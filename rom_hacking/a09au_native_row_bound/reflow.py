#!/usr/bin/env python3
"""TALK reflow only: same word-fill rule and 3-row pages, never cross control gaps.
Original bank slots immutable; per-row identity tags retained on new slots."""
from profile import *
from functools import lru_cache
WIDTH=340;BYTES=101
SP=b' '
# Text labels only. Option/dynamic/opaque/intentional blank records are untouched.
# The explicit space between two existing display rows represents their lexical separator.
def speech(rr):return tuple(v for i,(a,k) in enumerate(rr) for v in ((SP,) if i else ())+a)
@lru_cache(maxsize=100000)
def measures(a,route):
 payload=inline(a) # native expanded FontB bytes in BOTH routes, not the compact bank bytes
 # Direct F0 uses fontB advances; bank uses actual executable proportional/kerning table.
 return tw(a,'inline' if route=='inline' else 'mixed'),len(payload)+1
def fits(a,route):
 px,sz=measures(a,route);return 0<px<=WIDTH and sz<=BYTES
@lru_cache(maxsize=30000)
def paginate(a,route):
 words=[];cur=[]
 for x in a:
  if x==SP:
   if not cur:raise ValueError('multiple/leading spaces')
   words.append(tuple(cur));cur=[]
  else:cur.append(x)
 if not cur:raise ValueError('trailing space')
 words.append(tuple(cur));lines=[];cur=()
 for word in words:
  if not fits(word,route):raise ValueError('indivisible word')
  nxt=cur+(SP,)+word if cur else word
  if fits(nxt,route):cur=nxt
  else:lines.append(cur);cur=word
 if cur:lines.append(cur)
 assert speech([(x,route) for x in lines])==a and all(fits(x,route) for x in lines)
 for l,n in zip(lines,lines[1:]):
  first=n[:n.index(SP)] if SP in n else n
  assert not fits(l+(SP,)+first,route)
 return tuple(tuple(lines[i:i+3]) for i in range(0,len(lines),3))
class Bank:
 def __init__(self,e):
  self.e=e;self.old=e[BANK:];self.ids={};self.add=[]
  for i in range(COUNT):
   b=self.old[128*i:128*(i+1)];assert b[:3]==b'\x01\x7f\x1d' and struct.unpack_from('<I',b,124)[0]==0xa09a0000|i
   self.ids.setdefault(b[3:b.index(0,3)],i)
 def encode(self,a):
  t=mixed(a);assert len(inline(a))+1<=BYTES and len(t)+1<=BYTES
  if t not in self.ids:
   i=COUNT+len(self.add);assert i<32767
   self.ids[t]=i;self.add.append((b'\x01\x7f\x1d'+t+b'\0').ljust(124,b'\0')+struct.pack('<I',0xa09a0000|i))
  id=self.ids[t];k=id
  chars=[]
  for i in range(3):chars.append(k%95+32);k//=95
  assert not k and rid(bytes(chars[::-1]))==id
  return b'\x01\x7f\x1a'+bytes(chars[::-1])+b'\0'
 def payload(self,p,route):
  return b'\x02'.join(b''.join(b'\x01'+inline(x)+b'\0' if route=='inline' else self.encode(x) for x in pg) for pg in p)
 def validate(self,payload,pg,route):
  got=[];prev=0;prev_page=[]
  for m in R.finditer(payload):
   gap=payload[prev:m.start()];assert gap in (b'',b'\x02')
   if gap:got.append(tuple(prev_page));prev_page=[]
   t=m[0][1:-1]
   if route=='inline':x=norm(t,'inline')
   else:
    assert t[:2]==b'\x7f\x1a';i=rid(t[2:]);row=self.old[i*128:(i+1)*128] if i<COUNT else self.add[i-COUNT]
    assert struct.unpack_from('<I',row,124)[0]==0xa09a0000|i
    x=norm(row[3:row.index(0,3)],'bank')
   prev_page.append(x);prev=m.end()
  if prev_page:got.append(tuple(prev_page))
  assert prev==len(payload) and tuple(got)==pg
 def elf(self):
  # only the unique bank limit and the file-only appended tagged slots.
  g=struct.pack('<I',0x2d090000|COUNT);p=self.e.find(g);assert p==0x1897ec and self.e.find(g,p+1)<0
  n=COUNT+len(self.add);assert n<=32767
  b=self.e[:p]+struct.pack('<I',0x2d090000|n)+self.e[p+4:]+b''.join(self.add)
  assert b[BANK:BANK+len(self.old)]==self.old
  return b,{'old_slots':COUNT,'new_slots':len(self.add),'total_slots':n,'guard_file_offset':hex(p),'old_bank_unchanged':True}
def repack(b,rr):
 n,m=struct.unpack_from('<II',b);assert n==m==len(rr);h=8+32*n
 a=bytearray(b[:h]);off=struct.unpack_from('<I',b,8)[0];body=bytearray(b[h:h+off])
 for i,(ev,r) in enumerate(rr):
  struct.pack_into('<I',a,8+32*i,len(body));body+=r
 out=bytes(a+body);assert records(out)==rr
 # Only each offset can change in the directory; ID, metadata and order intact.
 for i in range(n):assert out[8+32*i+4:8+32*(i+1)]==b[8+32*i+4:8+32*(i+1)]
 return out
def transform(b,bank):
 rr=records(b);out=[];c=collections.Counter();examples=[];protected=collections.Counter();changed=[]
 for idx,(ev,r) in enumerate(rr):
  c['records']+=1;new=bytearray();pos=0;edits=0;plan=[]
  for g in groups(r):
   rows=[getrow(m) for m in g];k=classify(r,g,rows);c['groups']+=1;c['rows']+=len(g)
   if k!='prose':
    protected[k]+=1;c['protected_rows']+=len(g);continue
   route='inline' if all(k=='inline' for _,k in rows) or 2600000<=ev<2700000 else 'bank'
   # Avoid re-encoding explicit controls (checked in classify), preserve all exact words/punctuation.
   a=speech(rows);oldpages=tuple(tuple(x for x,k in pg) for pg in pages(r,g,rows))
   try:pg=paginate(a,route)
   except ValueError as er:
    protected['unfit_'+str(er)]+=1;c['protected_rows']+=len(g);continue
   c['eligible_groups']+=1;c['eligible_rows_before']+=len(g);c['eligible_rows_after']+=sum(map(len,pg));c['pages_before']+=len(oldpages);c['pages_after']+=len(pg)
   c['max_px']=max(c['max_px'],*(measures(x,route)[0] for t in pg for x in t));c['max_bytes_nul']=max(c['max_bytes_nul'],*(measures(x,route)[1] for t in pg for x in t))
   # Unchanged lines remain byte-exact, even if originally mixed/inline.
   if pg==oldpages:continue
   lo,hi=g[0].start(),g[-1].end();p=bank.payload(pg,route);bank.validate(p,pg,route)
   # Unbroken speech equivalence, exact controls outside the replacement, one row per NUL.
   assert speech([(x,route) for q in pg for x in q])==a
   new+=r[pos:lo]+p;pos=hi;plan.append((lo,hi,p));edits+=1;c['changed_groups']+=1;c['changed_'+route]+=1
   if ev in (101,2614001,2679011,2690001) or len(examples)<2:
    examples.append({'id':ev,'index':idx,'old_rows':sum(map(len,oldpages)),'new_rows':sum(map(len,pg)),'old_widths':[[tw(x,route) for x in q] for q in oldpages],'new_widths':[[measures(x,route)[0] for x in q] for q in pg]})
  if edits:
   new+=r[pos:];new=bytes(new)
   # Reverse replacement exactly: validates opaque commands + markers + speaker/voice boundaries.
   j=0;prev=0;rrr=bytearray()
   for lo,hi,p in plan:
    unchanged=r[prev:lo];assert new[j:j+len(unchanged)]==unchanged;j+=len(unchanged);rrr+=unchanged
    assert new[j:j+len(p)]==p;j+=len(p);rrr+=r[lo:hi];prev=hi
   rrr+=new[j:];assert bytes(rrr)==r
   out.append((ev,new));c['changed_records']+=1;changed.append(idx)
  else:out.append((ev,r))
 result=repack(b,out);assert all(a==d for (a,_),(d,_) in zip(rr,records(result)))
 return result,{'counts':dict(c),'protected':dict(protected),'examples':examples,'size_before':len(b),'size_after':len(result),'changed_indices':changed}
if __name__=='__main__':
 bank=Bank(E);result={}
 for p in sorted(Path('scripts').glob('*.dat')):
  b=p.read_bytes();n,q=transform(b,bank);result[p.name]=q
  print(p.name,q['counts'],q['protected'],len(n)-len(b),flush=True)
 print('BANK',bank.elf()[1]);Path('audit_candidate.json').write_text(json.dumps(result,indent=2))

