#!/usr/bin/env python3
"""RC11N: reproduce the remaining 101 base narrative targets from local original.
No cumulative ISO or distribution output. Do not run with -O.
"""
import collections,itertools,json,pathlib,re,struct,sys,hashlib
P=pathlib.Path;HERE=P(__file__).resolve().parent;RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11d'))
import mass_reinsert as mass
prev=mass.prev;ac=mass.ac;np=mass.np
if not __debug__:raise RuntimeError('Assertions required')
def pinned(name,digest):
 b=(HERE/name).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==digest
 return b.decode('utf-8')
FALSE={'Conviene usar con ellos objetos especiales para senadores','Las condiciones son las siguientes','Hay tres tipos','Pero presta atención a lo siguiente','Pero debes estar preparado','Magichange ofrece tres ventajas','Es una técnica práctica','Recuerda bien esta secuencia','Hay cinco tipos','Hay seis rangos','La magia se divide en cuatro elementos','Mas deben estar preparados'}
OM_CTX={
'110':{748:'4200030b012b00070200050a'},
'301':{885:'1127006401c8000b0000000b'},
'307':{1938:'4200030b0178000702000538'},
'402':{238:'7327006401c8000b0000000b'},
'602':{3941:'1027006401c8000b0000000b'},
'611':{245:'7327006401c8000b00000007'},
'801':{51:'000be43801649b75000b0000',1098:'020bee3801648fa0000b0000',1536:'010bf2380164b6c3000b0000'},
'802':{51:'000b483901649775000b0000'},
'805':{51:'000b743a01642677000b0000',907:'0e0b7c3a01647727000b0000'},
'806':{1391:'020be43a016472c6000b0000'},
'904':{51:'000b20610164457a000b0000'}}
terminal65={'653c00000b0000000bdb2b00','659600000b0000000bb35100'}
def cut_review(t,markers):
 if len(markers)==1 and markers[0].startswith('EXPLICIT:'):
  ev=markers[0].split(':')[1]
  if ev=='1436':
   assert t=='... ... ... ...Enhorabuena.'
   return ['...','...','...','...Enhorabuena.']
  assert ev in ('110','307','504','703') and t.startswith('...')
  rest=t[3:];marks={'110':['No me gusta'],'307':['Pero perecer','Si él muere'],'504':[],'703':[]}[ev]
  return ['...']+(mass.cut_text(rest,marks) if marks else [rest])
 return mass.cut_text(t,markers)
def groups_for(b,r):
 return [grp for g in mass.groups(b,r) for blank,it in itertools.groupby(g,lambda x:not x[2].strip()) if not blank for grp in [list(it)]]
def align_rows(b,r,j,ev):
 jp=[l for _,ls in j for l in ls];allowed=OM_CTX.get(ev,{})
 omit=[];out=[];i=0
 for x in r:
  if x[0] in allowed:
   assert b[x[0]-4:x[0]+8].hex()==allowed[x[0]],'pseudo command context'
   omit.append(x);continue
  if i<len(jp) and x[2]==jp[i]:out.append(x);i+=1
  elif not x[2].strip():omit.append(x)
  else:raise ValueError('unmatched native row')
 assert i==len(jp) and {a for a,z,t in omit if t.strip()}==set(allowed),'native alignment'
 return out,omit
def replace_rev(b,spans):
 out=bytearray();pos=0;rev=[]
 for a,z,v in spans:
  assert pos<=a<z<=len(b),'span bounds'
  out.extend(b[pos:a]);rev.append((len(out),b[a:z],v));out.extend(v);pos=z
 out.extend(b[pos:]);r=bytearray(out)
 for p,b0,v in reversed(rev):
  assert r[p:p+len(v)]==v
  r[p:p+len(v)]=b0
 assert r==b
 return bytes(out)
def whole_page_checks(b,r,spans):
 spanmap={a:(z,v) for a,z,v in spans};items=[];skip=-1
 for a,z,t in r:
  if a<skip:continue
  if a in spanmap:
   zz,v=spanmap[a];skip=zz
   cnt=[p.count(b'\x01') for p in v.split(b'\x02')]
   assert all(1<=x<=3 for x in cnt),'replacement row count'
   items.append((a,zz,cnt))
  else:items.append((a,z,[1]))
 prevz=None;count=0
 for a,z,cnt in items:
  if prevz!=a:count=0
  count+=cnt[0];assert count<=3,'combined page capacity'
  if len(cnt)>1:count=cnt[-1]
  prevz=z
def enhanced_plan(b,e,j,s,r,cuts,adv,enc,check=True):
 assert not set(e[6]+e[7])&mass.DYN
 assert len(j)==len(s),'turn mismatch'
 assert [x[2] for x in r]==[l for _,ls in j for l in ls],'row alignment'
 p=0;spans=[];proof=[]
 for ti,((_,ls),(_,ts)) in enumerate(zip(j,s)):
  g=r[p:p+len(ls)];p+=len(ls);assert g and ts,'empty turn'
  gs=groups_for(b,g)
  if not gs:
   assert all(not t.strip() for _,_,t in g) and ts==['[En blanco]'],'blank only'
   continue
  if ti in cuts:tx=cut_review(' '.join(ts),cuts[ti])
  elif len(gs)==1:tx=[' '.join(ts)]
  else:
   assert len(gs)==len(ts),'opaque editorial'
   tx=ts
  assert len(gs)==len(tx),'manual alignment'
  for rs,t in zip(gs,tx):
   a,z=rs[0][0],rs[-1][1];term=b[z] if z<len(b) else -1
   assert term in (1,2,3,9,10,11) or (term==-1 and z==len(b)) or (term==101 and b[z:z+12].hex() in terminal65),'terminal '+str(term)
   assert all(b[x:y]==b'\x01'+u.encode('cp932')+b'\0' for x,y,u in rs)
   assert [c for _,_,u in rs for c in u if c in mass.FIX]==[c for c in t if c in mass.FIX],'symbols'
   t=re.sub(r'\[(['+re.escape(''.join(sorted(mass.FIX)))+r'])\]',r'\1',t)
   filler=term==1 or any(x[1]==a and not x[2].strip() for x in r)
   if filler:
    lines=mass.rows_for(t,adv,enc)
    shape=1+sum(b[x[1]:y[0]]==b'\x02' for x,y in zip(rs,rs[1:]))
    # only expand within a single original page; adjacent rows checked globally.
    if shape==1:
     assert len(lines)<=3,'mixed page capacity'
     pg=[lines]
    else:pg=mass.layout_native(t,b,rs,term,True,adv,enc)
   else:pg=mass.layout_native(t,b,rs,term,False,adv,enc)
   assert ' '.join(l for p in pg for l in p)==t
   assert all(1<=len(p)<=3 and all(sum(map(adv,l))<=340 and len(enc(l))+1<=101 for l in p) for p in pg)
   payload=b'\x02'.join(b''.join(b'\x01'+enc(l)+b'\0' for l in p) for p in pg)
   spans.append((a,z,payload));proof.append(dict(span=[a,z],terminal=term,pages=len(pg),rows=sum(map(len,pg)),max_width=max(sum(map(adv,l)) for p in pg for l in p),payload_sha256=ac.sha(payload)))
 assert p==len(r) and spans,'coverage'
 if check:whole_page_checks(b,r,spans)
 return spans,proof
def direct(b,r,groups_text,adv,enc,allow_end=False):
 gs=groups_for(b,r);assert len(gs)==len(groups_text)
 spans=[];proof=[]
 for rows,t in zip(gs,groups_text):
  a,z=rows[0][0],rows[-1][1];term=b[z] if z<len(b) else -1
  assert term in (1,2,3,9,10,11) or (allow_end and term==-1 and z==len(b)),('term',term)
  assert all(b[x:y]==b'\x01'+u.encode('cp932')+b'\0' for x,y,u in rows)
  assert [c for _,_,u in rows for c in u if c in mass.FIX]==[c for c in t if c in mass.FIX],('symbols',t)
  t=re.sub(r'\[(['+re.escape(''.join(sorted(mass.FIX)))+r'])\]',r'\1',t)
  pg=mass.layout_native(t,b,rows,term,term==1,adv,enc)
  assert ' '.join(l for p in pg for l in p)==t
  assert all(1<=len(p)<=3 and all(sum(map(adv,l))<=340 and len(enc(l))+1<=101 for l in p) for p in pg)
  spans.append((a,z,b'\x02'.join(b''.join(b'\x01'+enc(l)+b'\0' for l in p) for p in pg)))
  proof.append((len(pg),sum(map(len,pg)),max(sum(map(adv,l)) for p in pg for l in p)))
 return spans,proof
def menu(b,r,j,s,ev,adv,enc):
 # select exactly the native count from adjacent opcode 0x14, preserving other opcodes.
 ixes=[i+1 for i,(x,y) in enumerate(zip(r,r[1:])) if y[0]-x[1]>=2 and b[y[0]-2]==20 and b[y[0]-1]==len(r)-i-1]
 assert len(ixes)==1,ixes
 ix=ixes[0]; assert len(j)==len(s)==2 and len(j[0][1])==ix and len(s[1][1])==len(r)-ix
 prompt=' '.join(s[0][1]);opts=s[1][1]
 # reviewed display alternatives; not master changes
 overrides={'・Volver al Mundo de los Objetos':'・Volver al Mundo de Objetos','・Salir del Mundo de los Objetos':'・Salir del Mundo de Objetos','・¡No te preocupes! ¡El gran Axel tiene un plan secreto!':'・¡Axel tiene un plan secreto!','・Armas exclusivas de humanoides':'・Armas de humanoides','・Armas exclusivas de monstruos':'・Armas de monstruos','・¿Qué es el dominio de armas?':'・¿Dominio de armas?'}
 opts=[overrides.get(t,t) for t in opts]
 lines=mass.rows_for(prompt,adv,enc);assert len(lines)<=3
 assert [u[2][0] for u in r[ix:]]==[x[0] for x in opts]
 sp=[(r[0][0],r[ix-1][1],b''.join(b'\x01'+enc(l)+b'\0' for l in lines))]
 for (a,z,t),v in zip(r[ix:],opts):
  assert len(enc(v))+1<=55 and sum(map(adv,v))<=272,(v,len(enc(v))+1)
  sp.append((a,z,b'\x01'+enc(v)+b'\0'))
 return sp,dict(options=opts,prompt=prompt,option_count=len(opts))
def mixed_plan(b,e,j,s,r,cuts,adv,enc):
 sp,proof=enhanced_plan(b,e,j,s,r,cuts,adv,enc,False)
 spanmap={a:(z,v) for a,z,v in sp}
 fixes=[]
 for gs in mass.groups(b,r):
  if not all(b[x[1]:y[0]]==b'' for x,y in zip(gs,gs[1:])):continue
  hits=[(a,spanmap[a]) for a,z,t in gs if a in spanmap]
  if len(hits)!=1:continue
  a,(z,v)=hits[0]
  untouched=[(x,y,t) for x,y,t in gs if x<a or x>=z]
  if not untouched or not all(not t.strip() for _,_,t in untouched):continue
  if b'\x02' in v:continue
  n=v.count(b'\x01');lead=sum(x<a for x,y,t in untouched);tail=len(untouched)-lead
  if n+lead+tail<=3:continue
  assert gs[-1][1]<len(b) and b[gs[-1][1]] in (2,3),'mixed terminal'
  chunks=[b'\x01'+x for x in v.split(b'\x01')[1:]]
  assert len(chunks)==n and all(x.endswith(b'\0') for x in chunks)
  # break only inside text payload, retain each native filler byte
  q=min(3-lead,n-1)
  assert q>=1 and n-q+tail<=3,'mixed split capacity'
  new=b''.join(chunks[:q])+b'\x02'+b''.join(chunks[q:])
  spanmap[a]=(z,new);fixes.append(dict(span=[a,z],leading_blank_rows=lead,trailing_blank_rows=tail,rows_before_break=q,rows_after_break=n-q,terminal=b[gs[-1][1]],target_sha256=ac.sha(new)))
  for x in proof:
   if x['span']==[a,z]:
    x['pages']=2;x['payload_sha256']=ac.sha(new);x['mixed_page_extension']=True
 new_sp=[(a,z,v) for a,(z,v) in sorted(spanmap.items())]
 whole_page_checks(b,r,new_sp)
 return new_sp,proof,fixes

def run(iso):
 assert ac.fsha(iso)==ac.ISO,'original ISO'
 orig,ph,sh=ac.unpack_talks(iso)
 assert (ph,sh)==('9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812','16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18')
 rr={n:ac.records(t) for n,t in orig.items()}
 master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
 entries={(s['id'],*e[:4]):e for s in master['narrative']['sections'] for e in s['entries']}
 labels={l for e in entries.values() for l in e[6].splitlines() if l.endswith('：')}
 freq=collections.Counter(m[1] for e in entries.values() for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
 known={l for l,c in freq.items() if c>=2 and not l.startswith('[') and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}-FALSE
 res,_,_=prev.c.ch.fo.font(prev.c.read(iso,511639552,5012594));_,a2,e2=prev.c.ch.ex.font_extra(res)
 fixed=mass.FIX|set('“”〈〉・→←ωξ〃Дж−♪＜＞')
 def adv(c):
  if c in fixed:
   a,b=c.encode('cp932');i=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40
   assert struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,'fixed glyph '+c
   return 15
  return a2(c)
 def enc(t):return b''.join(c.encode('cp932') if c in fixed else e2(c) for c in t)
 cuts={}
 for line in pinned('CUTS.tsv','44f07f65bf2041d6dc26722741f9d357a9b6bf3e').splitlines():
  ev,i,marks=line.split('\t');cuts.setdefault(ev,{})[int(i)]=marks.split('|')
 targets={}
 for line in pinned('TARGETS.tsv','0bc7775b4165b6ef78b18af559102d5cde14dd70').splitlines():
  loc,mode,h=line.split();bank,i=loc.split(':');targets[('talk00.dat' if bank=='00' else f'talk{bank}_jp.dat',int(i))]=(mode,h)
 assert len(targets)==101 and sum(n=='talk00.dat' for n,i in targets)==33
 owners=collections.defaultdict(list);copies=collections.defaultdict(list);bodies={}
 for k in entries:
  if k[0].startswith('DLC'):continue
  ev,o,b=rr[k[2]][int(k[3])];assert (ev,o)==(int(k[1]),int(k[4],16))
  bodies[k]=b;owners[b].append(k)
 for n,rs in rr.items():
  for i,(ev,o,b) in enumerate(rs):copies[b].append((n,i,ev))
 keys=[k for k in bodies if (k[2],int(k[3])) in targets];assert len(keys)==101
 changes=collections.defaultdict(dict);report=[]
 for k in sorted(keys):
  e=entries[k];b=bodies[k];ev=k[1];r=np.native_rows(b);j=np.jp_turns(e[6],labels);s=np.es_turns(e[7],len(j),known)
  assert set(owners[b])<=set(keys) and not set(e[6]+e[7])&mass.DYN
  s=[[('Champloo' if a=='Champloo [etiqueta original' else a),[(t.removeprefix('Sakakibara]: ') if a=='Champloo [etiqueta original' else t) for t in ts]] for a,ts in s]
  if ev in ('1709','1808','1908'):
   n={'1709':2,'1808':3,'1908':4}[ev];assert j[-1][1][-2:]==[f'アクターレ編 第{n}話','-'*72] and s[-1][1][-2:]==[f'Campaña de Axel — Episodio {n}','-'*72]
   j[-1][1]=j[-1][1][:-2];s[-1][1]=s[-1][1][:-2]
  if ev=='2003889':
   assert len(j)==len(s)==1 and len(j[0][1])==39 and len(r)==18 and j[0][1][18]=='='*72 and j[0][1][19]=='追加ダウンロードコンテンツ（日本版）'
   j[0][1]=j[0][1][:18]
  if ev=='2002056':
   assert len(j)==2 and len(s)==1
   t=' '.join(s[0][1]);mark=' ¡Ven después';assert t.count(mark)==1
   a,z=t.split(mark);s=[[s[0][0],[a]],['',['¡Ven después'+z]]]
  if ev=='2002686':
   assert len(j)==2 and len(s)==1 and s[0][1][-1].startswith('Para celebrar el comienzo')
   s=[[s[0][0],s[0][1][:-1]],['',[s[0][1][-1]]]]
  if ev=='2002441':
   assert s[1][1]==['¡El «Héroe de la Tierra Kurtis» se ha unido al grupo con la condición de permanecer exclusivamente en la Tierra de los Shura!']
   s[1][1]=['Con la condición de permanecer exclusivamente en la Tierra de los Shura, ¡el «Héroe de la Tierra Kurtis» se ha unido al grupo!']
  mode,h=targets[(k[2],int(k[3]))];om=[]
  if mode in ('O','W','M'):
   assert [x[2] for x in r]==[l for _,ls in j for l in ls],'row alignment'
   if mode=='O':
    s=[(a,[t.replace('〈','＜').replace('〉','＞') for t in ls]) for a,ls in s]
    sp,proof,_=mass.plan(b,e,j,s,r,{},adv,enc)
   elif mode=='W':
    assert ev.startswith('480000') and len(r)==6 and len(s)==2
    sp,proof=direct(b,r,[' '.join(s[0][1]),s[1][0]+': '+' '.join(s[1][1])],adv,enc)
   else:
    if ev=='1721':s[1][1][1]='・¡Tengo un plan secreto!'
    sp,proof=menu(b,r,j,s,ev,adv,enc)
  else:
   r,om=align_rows(b,r,j,ev)
   if mode=='P':sp,proof,_=mass.plan(b,e,j,s,r,cuts.get(ev,{}),adv,enc)
   elif mode=='X':sp,proof,_=mixed_plan(b,e,j,s,r,cuts.get(ev,{}),adv,enc)
   else:
    assert mode=='E'
    sp,proof=enhanced_plan(b,e,j,s,r,cuts.get(ev,{}),adv,enc)
  assert not any(a<z0 and z>a0 for a,z,_ in sp for a0,z0,_ in om),'omitted row overlap'
  new=replace_rev(b,sp);assert ac.sha(new)==h,('target hash',k,ac.sha(new),h)
  for n,i,ev0 in copies[b]:
   assert i not in changes[n];changes[n][i]=new
  report.append(dict(key=k,mode=mode,source_sha256=ac.sha(b),target_sha256=h,physical_copies=len(copies[b]),delta=len(new)-len(b),proof=proof))
 assert sum(map(len,changes.values()))==295
 members={}
 for n,ch in changes.items():
  t=orig[n];cap=len(t)+sum(max(0,len(v)-len(rr[n][i][2])) for i,v in ch.items())
  nt=prev.c.compact.fixed_member(t,ch,[],cap);nr=ac.records(nt);assert len(nr)==len(rr[n])
  for i,((ev,o,b),(v,oo,nb)) in enumerate(zip(rr[n],nr)):assert v==ev and nb==ch.get(i,b)
  members[n]=nt
 assert len(members)==18 and sum(len(rr[n]) for n in members)==16136
 return dict(version='RC11N',prepared=101,physical_copies=295,unchanged_records=15841,entries=report,member_sizes={n:len(t) for n,t in members.items()},installed=0,dlc_modified=0,runtime_certified=False,release_allowed=False),members,res
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=P);p.add_argument('report',type=P);a=p.parse_args()
 q,_,_=run(a.original)
 with a.report.open('x',encoding='utf-8') as f:json.dump(q,f,ensure_ascii=False,indent=2);f.write('\n')
 print(q['prepared'],q['physical_copies'],q['unchanged_records'])
