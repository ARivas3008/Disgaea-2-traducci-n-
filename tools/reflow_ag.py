"""A09AG TALK pagination audit and native reflow: three rows per intermediate page.
Preserves the sequence of dialogue words and all non-pagination opcodes.
Only ordinary homogeneous dialogue groups ending 02/03 are automatically repacked.
"""
import hashlib,struct,json,mmap,sys,re,zipfile,collections as C
from pathlib import Path
from functools import lru_cache
from native_b import dec,start,nis
from pag_probe import recs,ROW,decode,token_width
from probe_more import inv
from fit import width as awidth
from probe import Virtual
import fix_vote as base
from make_recovery_v import build as delta_build
from vcdiff import spans
LIM=320;BANK_BYTES=64;INLINE_BYTES=100
B1=0x241800;B2=0x392800;N1=10529;N2=10640
# Native CP932 symbols embedded in Spanish tutorial rows. Each is a
# full-width glyph; 15px is the native cell upper bound.
SYMS={bytes.fromhex(x) for x in ('875f','81a2','818f','819b','81a0','8167','8168','8140','8145','8190','8183','8184')}
BANK_MARK=re.compile(rb'\x01\x7f\x1a[\x20-\x7e]{3}\x00')
def bank_id(row):return sum((x-32)*95**(2-j) for j,x in enumerate(row[2:]))
def bank_ref(ix):return b'\x01\x7f\x1a'+bytes(32+ix//95**j%95 for j in (2,1,0))+b'\0'
def slot(e,ix,b=B2):
 p=b+ix*128;v=e[p:p+128];assert v[:3]==b'\x01\x7f\x1d';return v[3:].split(b'\0')[0]
def bank_slot(t):
 b=b'\x01\x7f\x1d'+t+b'\0';assert len(b)<=128;return b.ljust(128,b'\0')
def groups(rb):
 rr=list(ROW.finditer(rb));j=0
 while j<len(rr):
  k=j+1
  while k<len(rr) and rb[rr[k-1].end():rr[k].start()] in (b'',b'\x02'):k+=1
  rows=rr[j:k];pages=[1]
  for a,b in zip(rows,rows[1:]):
   if rb[a.end():b.start()]==b'\x02':pages.append(1)
   else:pages[-1]+=1
  yield rows,tuple(pages),rb[rows[-1].end():rows[-1].end()+1]
  j=k
def classify(e,r):
 if len(r)==5 and r[:2]==b'\x7f\x1a' and all(32<=x<=126 for x in r[2:]):
  ix=bank_id(r)
  if ix<N2:return 'bank',ix,slot(e,ix)
 if len(r)%2==0 and r and all((r[i]==0xf0 and (r[i+1] in inv or r[i+1] in (0xbc,0xbd,0xbe))) or r[i:i+2] in SYMS for i in range(0,len(r),2)):return 'inline',None,r
 return 'special',None,r
def inline_to_bank(b):
 # Convert only known glyph pairs. ASCII glyphs regain the existing bank
 # representation; accents and native non-ASCII glyphs remain byte-exact.
 out=bytearray()
 for i in range(0,len(b),2):
  x=b[i:i+2]
  if x in SYMS:out.extend(x);continue
  assert len(x)==2 and x[0]==0xf0
  ch=inv.get(x[1])
  if ch is not None and ord(ch)<128:out.append(ord(ch))
  else:out.extend(x)
 return bytes(out)
def getw(e,fn,ft,kind,b):
 if kind=='bank':return awidth(e,b)
 if kind=='inline':
  w=0
  for i in range(0,len(b),2):
   if b[i:i+2] in SYMS:w+=15;continue
   if b[i]!=0xf0:return None
   x=b[i+1];q=0x2360+x;g=struct.unpack_from('<H',fn,q*2)[0];a=15-(struct.unpack_from('<H',ft,q*2)[0]>>8)
   if not(g and 0<a<=15):return None
   w+=a
  return w
 return None
def page_pattern(n):return tuple([3]*(n//3)+([n%3] if n%3 else []))
def wrap(e,fn,ft,kind,lines):
 sp=b' ' if kind=='bank' else b'\xf0\xbb';cap=BANK_BYTES if kind=='bank' else INLINE_BYTES
 if any(not x or x.startswith(sp) or x.endswith(sp) for x in lines):return None
 sentence=sp.join(lines);words=sentence.split(sp)
 if any(not x for x in words):return None
 def fits(x):
  w=getw(e,fn,ft,kind,x)
  return w is not None and w<=LIM and len(x)<=cap
 if any(not fits(w) for w in words):return None
 rr=[];cur=words[0]
 for w in words[1:]:
  cand=cur+sp+w
  if fits(cand):cur=cand
  else:rr.append(cur);cur=w
 rr.append(cur)
 # Avoid a tiny last line without changing the number of lines or creating 2+2.
 if len(rr)>1 and getw(e,fn,ft,kind,rr[-1])<85:
  while getw(e,fn,ft,kind,rr[-1])<85:
   p=rr[-2].rsplit(sp,1)
   if len(p)!=2:break
   a,w=p;b=w+sp+rr[-1]
   if not fits(b) or getw(e,fn,ft,kind,a)<100:break
   rr[-2:]=[a,b]
 assert sp.join(rr)==sentence and all(fits(x) for x in rr)
 return tuple(rr)
def plan_talk(b,e,fn,ft,mutable_bank=True):
 out=[];hist=C.Counter();endhist=C.Counter();skip=C.Counter();before_widths=C.Counter();after_widths=C.Counter();fixed=0;cases=[];special=0
 # Plan cached across repeated NPC content, without conflating different endings.
 cache={}
 for i,(ev,rb) in enumerate(recs(b)):
  ops=[]
  for rows,pages,end in groups(rb):
   hist[str(pages)]+=1;endhist[end.hex()]+=1
   cls=[classify(e,r[0][1:-1]) for r in rows];types=set(x[0] for x in cls)
   for kind,ix,t in cls:
    w=getw(e,fn,ft,kind,t)
    if w is not None:before_widths[w]+=1
    else:special+=1
   mixed=types=={'bank','inline'}
   if 'special' in types or (len(types)!=1 and not mixed):skip['special_or_mixed']+=1;continue
   kind='bank' if mixed else cls[0][0]
   if kind=='bank' and not mutable_bank:skip['bank_dlc']+=1;continue
   if end not in (b'\x02',b'\x03') and not(end in (b'\x14',b'\x09') and kind=='inline' and len(pages)>1):skip['other_native_boundary']+=1;continue
   widths0=tuple(getw(e,fn,ft,k,t) for k,ix,t in cls)
   if mixed and not (any(w>LIM for w in widths0) or any(x<3 for x in pages[:-1])):
    skip['mixed_already_valid']+=1;continue
   old=tuple(inline_to_bank(t) if mixed and k=='inline' else t for k,ix,t in cls)
   # Not a word-wrap continuation if the text uses visible list markers or
   # deliberate indentation. Preserve such native lines.
   if any(t.startswith((b'\x81E',b'\x81@')) for t in old):skip['list_or_layout']+=1;continue
   if kind=='bank' and any(x[1] is not None and x[1]<N1 and slot(e,x[1],B1)!=x[2] for x in cls):skip['divergent_bank_slot']+=1;continue
   key=(kind,old)
   if key not in cache:cache[key]=wrap(e,fn,ft,kind,old)
   new=cache[key]
   if new is None:skip['nonwrappable']+=1;continue
   pat=page_pattern(len(new))
   # Never create extra pages unless an existing line exceeds the proven width/cap.
   wide=any(w>LIM for w in widths0) or any(getw(e,fn,ft,kind,x)>LIM or len(x)>(BANK_BYTES if kind=='bank' else INLINE_BYTES) for x in old)
   if len(pat)>len(pages) and not wide:skip['would_add_pages']+=1;continue
   # Leave short one-line utterances and already well-filled pages unchanged;
   # rewrap only if it decreases rows/pages, or restores all intermediate pages
   # to three rows, fixes a too-wide line, or uses materially more space.
   oldw=widths0
   neww=tuple(getw(e,fn,ft,kind,x) for x in new)
   if new==old and pat==pages and not mixed:skip['already_valid']+=1;continue
   if not(wide or len(new)<len(old) or pat!=pages or (len(new)==len(old) and any(a<240 and c>a+25 for a,c in zip(oldw[:-1],neww[:-1])))):
    skip['already_valid']+=1;continue
   if len(new)>len(old) and not wide:skip['would_add_rows']+=1;continue
   p0,p1=rows[0].start(),rows[-1].end()
   ops.append(dict(lo=p0,hi=p1,kind=kind,old=old,new=new,old_ids=[x[1] for x in cls if x[1] is not None],before=pages,after=pat,ow=oldw,nw=neww,mixed=mixed))
   fixed+=1
   if ev==309 and i==938:cases.append({'event':ev,'record':i,'before':pages,'after':pat,'before_widths':oldw,'after_widths':neww,'text_bytes_preserved':True})
  out.append((ev,rb,ops))
 return out,{'records':len(out),'groups_total':sum(hist.values()),'rows_measured':sum(before_widths.values()),'special_rows':special,'groups_before':dict(hist),'groups_planned':fixed,'skip':dict(skip),'max_before':max(before_widths,default=0),'over320_before':sum(v for w,v in before_widths.items() if w>LIM),'reported_event':cases}

def rebuild_talk(b,plan,alloc,keep_size=False):
 n=len(plan);h=8+32*n;head=bytearray(b[:h]);body=bytearray(b[h:h+struct.unpack_from('<I',b,8)[0]])
 log=C.Counter();hist=C.Counter();nwide=0;changed=0
 for i,(ev,rb,ops) in enumerate(plan):
  struct.pack_into('<I',head,8+32*i,len(body));res=bytearray();p=0
  for op in ops:
   a,z=op['lo'],op['hi'];res+=rb[p:a];p=z
   rows=[bank_ref(alloc[t]) if op['kind']=='bank' else b'\x01'+t+b'\0' for t in op['new']]
   new=b''.join(row+(b'\x02' if (j+1)%3==0 and j+1<len(rows) else b'') for j,row in enumerate(rows))
   assert op['after']==page_pattern(len(rows))
   res+=new;log['groups']+=1;log['mixed_groups']+=op['mixed'];log['old_pages']+=len(op['before']);log['new_pages']+=len(op['after'])
   log['old_rows']+=len(op['old']);log['new_rows']+=len(op['new'])
   for w in op['nw']:nwide+=w>LIM
  res+=rb[p:];body+=res;changed+=bool(ops)
  for _,pg,_ in groups(res):hist[str(pg)]+=1
 out=bytes(head+body)
 if keep_size:
  assert len(out)<=len(b),('start grew',len(out),len(b))
  # Preserved native terminator in final record; existing padding already zero.
  assert b.endswith(b'\0'*16)
  out+=b'\0'*(len(b)-len(out))
 assert len(recs(out))==len(plan)
 # Independently reconstruct original data by replacing each planned span
 # with original bytes; all non-text controls and record metadata preserved.
 for i,((ev,old,ops),(nev,new)) in enumerate(zip(plan,recs(out))):
  assert nev==ev and head[8+32*i+4:8+32*(i+1)]==b[8+32*i+4:8+32*(i+1)]
  if i==n-1 and keep_size:new=new[:len(new)-(len(out)-len(head+body))] if len(out)>len(head+body) else new
  cur=0;last=0
  for op in ops:
   a,z=op['lo'],op['hi'];gap=old[last:a];assert new[cur:cur+len(gap)]==gap;cur+=len(gap)
   rows=[bank_ref(alloc[t]) if op['kind']=='bank' else b'\x01'+t+b'\0' for t in op['new']]
   built=b''.join(row+(b'\x02' if (j+1)%3==0 and j+1<len(rows) else b'') for j,row in enumerate(rows))
   assert new[cur:cur+len(built)]==built;cur+=len(built);last=z
  assert new[cur:]==old[last:]
 log['records_changed']=changed;log['changed_width_violations']=nwide
 return out,dict(log),dict(hist)

def refs(data):
 return {bank_id(m[0][1:-1]) for m in BANK_MARK.finditer(data) if bank_id(m[0][1:-1])<N2}
def allocate(e,plans,external):
 # Keep any original index still referenced by unchanged lines (and all
 # possible references outside the audited TALK tables). Reuse only dead slots.
 pinned=set(external);needed=set();allold=set()
 for plan in plans.values():
  for _,rb,ops in plan:
   p=0
   for op in ops:
    pinned.update(refs(rb[p:op['lo']]));p=op['hi']
    if op['kind']=='bank':
     needed.update(op['new']);allold.update(op['old_ids'])
   pinned.update(refs(rb[p:]))
 # Non-referenced original slots that are not being replaced remain untouched.
 # Also protect duplicate bank mismatches and the end of the smaller bank.
 pinned.update(i for i in range(N1) if slot(e,i,B1)!=slot(e,i,B2));pinned.update(range(N1,N2))
 orig={};valid={}
 for i in range(N1):
  t=slot(e,i)
  if slot(e,i,B1)==t:
   orig.setdefault(t,[]).append(i)
 alloc={}
 for t in sorted(needed):
  choices=orig.get(t,[])
  if choices:
   ix=next((i for i in choices if i in pinned),choices[0]);alloc[t]=ix;pinned.add(ix)
 free_set=set(range(N1))-pinned
 free=iter(sorted(free_set,key=lambda i:(i not in allold,i)))
 missing=sorted(needed-alloc.keys());avail=len(free_set)
 print('bank needed',len(needed),'new',len(missing),'available',avail,'external',len(external),flush=True)
 if len(missing)>avail:raise ValueError(('bank slots shortage',len(missing),avail))
 out=bytearray(e)
 for t in missing:
  i=next(free);assert i<N1
  alloc[t]=i
  for b in [B1,B2]:out[b+i*128:b+(i+1)*128]=bank_slot(t)
 assert len(out)==len(e)
 assert all(slot(out,i)==slot(e,i) for i in pinned)
 return bytes(out),alloc,{'changed_slots':len(missing),'reused_original_rows':len(needed)-len(missing),'protected_slots':len(pinned),'external_refs':len(external)}

def audit_talk(b,e,fn,ft):
 c=C.Counter();wmax=C.defaultdict(int)
 for _,rb in recs(b):
  for rows,pg,end in groups(rb):
   c['groups']+=1;c['pages']+=len(pg);c['full_pages']+=sum(x==3 for x in pg)
   c['intermediate_pages_under3']+=sum(x<3 for x in pg[:-1])
   c['pages_over3']+=sum(x>3 for x in pg)
   for m in rows:
    kind,ix,t=classify(e,m[0][1:-1]);w=getw(e,fn,ft,kind,t)
    if w is None:c['special_rows']+=1;continue
    c['measured_rows']+=1;wmax[kind]=max(wmax[kind],w);c['over320']+=w>LIM
 return {**c,'max_width_px':dict(wmax)}
def repack_nis(pack,replacements):
 n=struct.unpack_from('<I',pack,12)[0];rows=[]
 for i in range(n):
  q=16+44*i;name=pack[q:q+32].split(b'\0')[0].decode();pos,l=struct.unpack_from('<II',pack,q+32);rows.append((q,name,pos,l))
 out=bytearray(pack[:rows[0][2]])
 for q,name,p,l in rows:
  out.extend(b'\0'*(-len(out)%2048))
  data=replacements.get(name,pack[p:p+l]);struct.pack_into('<II',out,q+32,len(out),len(data));out.extend(data)
 assert len(out)<=len(pack),('pack grew',len(out),len(pack))
 out.extend(b'\0'*(len(pack)-len(out)))
 assert dict(nis(out))=={**dict(nis(pack)),**replacements}
 return bytes(out)
def replace_start(raw,name,new):
 d=dict(start(raw));old=d[name];assert len(old)==len(new)
 p=raw.index(old);assert raw.count(old)==1;out=raw[:p]+new+raw[p+len(old):];assert dict(start(out))=={**d,name:new}
 return out

def build_base(src,af,out,dlc_in=None):
 base.AA='f9487288f69a63107b0172079b1270b293331e0503359a00458514945067c421'
 with src.open('rb') as f,af.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  assert base.sha(s)==base.JP and base.sha(d)=='c0ee878e6e432c5b9f4030f992be28d9abf096d2db03f91df77b1206a389c1bb'
  v=Virtual(d,s);tree=v.tree();p=lambda name:'/PSP_GAME/'+('SYSDIR/' if name=='EBOOT.BIN' else 'USRDIR/')+name
  read=lambda name:v.read(*tree[p(name)])
  e=read('EBOOT.BIN');raw=dec(read('START_JP.LZS'));sp=read('SCRIPTPACK.DAT')
  st=dict(start(raw));sc=dict(nis(sp));fn,ft=st['fontB.fnt'],st['fontB.ftd']
  talks={k:b for k,b in {**st,**sc}.items() if k.startswith('talk') and k.endswith('.dat')}
  other={k:b for k,b in {**st,**sc}.items() if k not in talks}
  external=set().union(*(refs(b) for b in other.values()))
  external.update(refs(dec(read('START_VM_JP.LZS'))))
  # Check every remaining ISO file for exact reference marker; conservative
  # collision protection is harmless and avoids modifying shared IDs.
  for path,(o,n) in tree.items():
   if path in {p(x) for x in ['EBOOT.BIN','START_JP.LZS','SCRIPTPACK.DAT','START_VM_JP.LZS']}:continue
   if n>0:
    for q in range(0,n,8*1024*1024):external.update(refs(v.read(o+q,min(n-q,8*1024*1024+6))))
  dlctalks={}
  if dlc_in:
   with zipfile.ZipFile(dlc_in) as z:
    seen=set()
    for name in z.namelist():
     b=z.read(name);h=base.sha(b)
     if h in seen:continue
     seen.add(h);dlcst=dict(start(dec(dict(nis(b))['start_jp.lzs'])))
     dt=dlcst['talk00.dat'];dlctalks.setdefault(base.sha(dt),dt)
     for k,x in dlcst.items():
      if k!='talk00.dat':external.update(refs(x))
  plans={};report={};dplans={};dqa={}
  for name,b in talks.items():
   plans[name],report[name]=plan_talk(b,e,fn,ft)
  for h,b in dlctalks.items():
   dplans[h],dqa[h]=plan_talk(b,e,fn,ft)
  newe,alloc,bankqa=allocate(e,{**plans,**dplans},external)
  dnew={}
  for h,b in dlctalks.items():
   nr,log,hist=rebuild_talk(b,dplans[h],alloc,keep_size=True)
   dqa[h].update(log);dqa[h]['groups_after']=hist;dqa[h]['final_audit']=audit_talk(nr,newe,fn,ft)
   dnew[h]=nr
  reps={}
  for name,b in talks.items():
   res,log,hist=rebuild_talk(b,plans[name],alloc,keep_size=name=='talk00.dat');report[name].update(log);report[name]['groups_after']=hist;report[name]['final_audit']=audit_talk(res,newe,fn,ft)
   print(name,log,flush=True);reps[name]=res
  assert len(newe)==len(e)
  newraw=replace_start(raw,'talk00.dat',reps.pop('talk00.dat'))
  newstart=base.exact_encode(read('START_JP.LZS'),newraw)
  newsc=repack_nis(sp,reps)
  result=base.compose(v,[(tree[p('EBOOT.BIN')][0],newe),(tree[p('START_JP.LZS')][0],newstart),(tree[p('SCRIPTPACK.DAT')][0],newsc)],out)
  result['A09AF_iso_sha256']=result.pop('A09AA_iso_sha256');result.update({'bank':bankqa,'talk':report,'max_width_px_per_row':[LIM]*3,'max_bank_payload_bytes':BANK_BYTES,'max_inline_payload_bytes':INLINE_BYTES,'audio_and_other_iso_members_unchanged':True,'runtime_certified':False})
  out.with_suffix('.qa.json').write_text(json.dumps(result,indent=2)+'\n')
  print('base patch created',result['target_sha256'],result['patch_bytes'],flush=True)
  return dnew,dqa
def apply_delta(a,d):
 return b''.join(d[db:db+n] if sb is None else a[sb:sb+n] for _,n,db,sb in spans(d))
def build_dlc(inp,out,dnew,dqa):
 report={'base':'A09AC 18 EDAT exact','max_width_px_per_row':[LIM]*3,'max_inline_payload_bytes':INLINE_BYTES,'runtime_certified':False,'entries':[]};seen={}
 with zipfile.ZipFile(inp) as zin,zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as zout:
  for name in zin.namelist():
   a=zin.read(name);h=base.sha(a)
   if h not in seen:
    m=dict(nis(a));blob=m['start_jp.lzs'];raw=dec(blob);talk=dict(start(raw))['talk00.dat']
    key=base.sha(talk);new=dnew[key];qa=dqa[key]
    nr=replace_start(raw,'talk00.dat',new);fix=base.exact_encode(blob,nr);p=a.index(blob);dst=a[:p]+fix+a[p+len(blob):]
    assert dict(nis(dst))=={**m,'start_jp.lzs':fix}
    delta=bytes(delta_build(a,dst));assert apply_delta(a,delta)==dst
    seen[h]=(delta,{'source_sha256':h,'target_sha256':base.sha(dst),'patch_sha256':base.sha(delta),'audit':qa,'other_members_unchanged':True})
    print('DLC',name,qa['groups'],qa['old_pages'],qa['new_pages'],flush=True)
   delta,qa=seen[h];dn=name+'.xdelta';zout.writestr(dn,delta);report['entries'].append({'file':name,'patch':dn,**qa})
  zout.writestr('MANIFIESTO.json',json.dumps(report,indent=2));zout.writestr('LEEME.txt','Parchear los 18 EDAT de A09AC exactos. No aplicar sobre EDAT originales. A09AG reflujo TALK; usar junto con la ISO A09AG. No mezclar estos DLC con ISO anterior. Audio y otros miembros intactos; falta prueba visual.')
 with zipfile.ZipFile(out) as z:assert z.testzip() is None
 out.with_suffix('.qa.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 src,af,out,dlc,dout=map(Path,sys.argv[1:]);dnew,dqa=build_base(src,af,out,dlc);build_dlc(dlc,dout,dnew,dqa)
