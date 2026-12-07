#!/usr/bin/env python3
"""RC09: exact native intervention/choice/control analysis and reference dispatch.

No MIPS hook is installed here. All native records remain original. Only
verified source spans are eligible for a reference overlay; unknown controls
and ambiguous boundaries stay blocked. RC08 coverage is never promoted here.
"""
import argparse, collections, hashlib, json, re, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RH=HERE.parent
sys.path[:0]=[str(RH/x) for x in ('v94_rc04','v94_rc05','start_jp','v93_s01')]
import reconstruct_diagnostic as font
import persistent_layout as pl
import start_jp_tool as st
import apply_system as ds
MASTER='95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45'
PACK='9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812'
START='16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18'
CONTROLS=set('＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×')
LABEL=re.compile(r'^([^:：]{1,80})[:：]\s*(.*)$')
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def master_at(p):
 b=p.read_bytes();need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==MASTER,'master pin')
 return json.loads(b)
def read_talk(t):
 n,m=struct.unpack_from('<II',t);base=8+32*n
 need(n==m and base<=len(t),'TALK header')
 off=[base+struct.unpack_from('<I',t,8+32*i)[0] for i in range(n)]+[len(t)]
 need(all(base<=a<=b<=len(t) for a,b in zip(off,off[1:])),'TALK offsets')
 return [(struct.unpack_from('<I',t,8+32*i+4)[0],off[i],t[off[i]:off[i+1]]) for i in range(n)]
def originals(pack,start,dlc):
 need(sha(pack)==PACK and sha(start)==START,'original resource pin')
 assets=st.assets(st.decode(start));members={'talk00.dat':assets['talk00.dat']}
 for h in range(16,16+44*struct.unpack_from('<I',pack,12)[0],44):
  n=pack[h:h+32].split(b'\0')[0].decode();o,z=struct.unpack_from('<II',pack,h+32)
  if n.startswith('talk'):members[n]=pack[o:o+z]
 base={n:read_talk(t) for n,t in members.items()};variants=[]
 need(sha((dlc/'PARAM.PBP').read_bytes())==ds.PBP_SHA,'DLC PBP pin')
 for first,last,sh,eh,*_ in ds.VARIANTS:
  for i in range(first,last):
   ed=(dlc/f'DL_JP_{i:02d}.EDAT').read_bytes()
   need(sha(ed)==eh and sha(st.get(ed))==sh,'DLC pin')
   if i==first:
    variants.append({'range':[first,last],'talk':read_talk(st.assets(st.decode(st.get(ed)))['talk00.dat'])})
 return base,variants
def codec(start):
 res,_,_=font.font(start);fnt,ftd=res['fontB.fnt'],res['fontB.ftd'];a,e=pl.font_codec(fnt,ftd)
 aliases={'【':0xbc,'】':0xbd,'♪':0xbe};width={}
 for c,t in aliases.items():
  x,y=c.encode('cp932');i=96+((x-0x81) if x<0xe0 else x-0xe0+31)*192+y-0x40
  need(struct.unpack_from('<H',fnt,2*i)[0]!=0,'missing RC08 glyph')
  width[c]=15-(struct.unpack_from('<H',ftd,2*i)[0]>>8)
 return lambda c:width[c] if c in width else a(c),lambda s:b''.join(bytes((0xf0,aliases[c])) if c in aliases else e(c) for c in s)
def jp_turns(t,labels):
 out=[];cur=None
 for l in t.strip().splitlines():
  if not l:continue
  if l in labels:cur=[l,[]];out.append(cur)
  else:
   if cur is None:cur=['',[]];out.append(cur)
   cur[1].append(l)
 return out
def es_turns(t,n,known):
 out=[];cur=None
 for i,l in enumerate(x for x in t.strip().splitlines() if x.strip()):
  m=LABEL.match(l)
  if m and (m[1] in known or m[1].startswith('Interlocutor no identificado') or (i==0 and n==1 and not any(x in m[1] for x in '【】!?¿¡.«»…') and len(m[1].split())<=12)):
   cur=[m[1],[]];out.append(cur)
   if m[2]:cur[1].append(m[2])
  else:
   if cur is None:cur=['',[]];out.append(cur)
   cur[1].append(l)
 return out
def native_rows(body):
 out=[]
 for m in re.finditer(rb'\x01([^\x00\x01-\x1f]+)\x00',body):
  try:s=m[1].decode('cp932')
  except UnicodeDecodeError:continue
  # CP932 roundtrip, including the row opcode and NUL.
  if b'\x01'+s.encode('cp932')+b'\0'==m[0]:out.append((m.start(),m.end(),s))
 return out
def control_sequence(t):return [c for c in t if c in CONTROLS]
def page_count(body,rr):
 return 1+sum(body[x[1]:y[0]]==b'\x02' for x,y in zip(rr,rr[1:]))
def groups(body,rr):
 out=[[]]
 for i,x in enumerate(rr):
  if i and body[rr[i-1][1]:x[0]] not in (b'',b'\x02'):out.append([])
  out[-1].append(x)
 return out
def span(body,rr,pages,kind='dialogue'):
 a,z=rr[0][0],rr[-1][1]
 return {'start':a,'end':z,'source_sha256':sha(body[a:z]),'terminal':body[z] if z<len(body) else -1,'kind':kind,'pages':pages}
def paginate(t,a,e):
 return pl.paginate(t,340,101,a,e)
def choice_plan(body,rr,jp,es,a,e):
 # A single observed 14 N prompt boundary, followed by N exact source
 # rows; action bytes between options are opaque and preserved verbatim.
 marks=[i for i,(x,y) in enumerate(zip(rr,rr[1:])) if len(body[x[1]:y[0]])==2 and body[x[1]]==20]
 need(len(marks)==1,'no unique prompt')
 p=marks[0]+1;n=body[rr[p-1][1]+1]
 need(n>=2 and p+n==len(rr),'choice not final')
 need(all(body[x[1]:y[0]] in (b'',b'\x02') for x,y in zip(rr[:p],rr[1:p])),'opaque prompt')
 for i in range(p,len(rr)-1):
  gap=body[rr[i][1]:rr[i+1][0]]
  need(gap.endswith(b'\x14') or gap.endswith(bytes((0x14,n-(i-p)-1))),'option boundary')
 jp=[l for _,ls in jp for l in ls];txt=[l for _,ls in es for l in ls]
 need(len(txt)>n,'missing options')
 prompt=' '.join(txt[:-n]);opts=txt[-n:]
 need(not control_sequence(prompt+''.join(opts)),'control')
 bullets=all(jp[p+i].startswith(('・','→','←')) and opts[i].startswith(jp[p+i][0]) for i in range(n))
 yesno=n==2 and jp[p:]==['はい','いいえ'] and opts==['Sí','No']
 need(bullets or yesno,'ambiguous option labels')
 pg=paginate(prompt,a,e);need(len(pg)==page_count(body,rr[:p]),'prompt pages')
 # Keep the original menu limits (not the enlarged dialogue profile).
 # These are conservative candidate bounds, not a certification of menu renderer.
 for t in opts:
  opt=b''.join(c.encode('cp932') if c in '・→←' else e(c) for c in t)
  need(len(opt)+1<=55 and sum(15 if c in '・→←' else a(c) for c in t)<=272,'option original bounds')
 return [span(body,rr[:p],pg)]+[span(body,[x],[[t]],'option') for x,t in zip(rr[p:],opts)]
def dialogue_plan(body,rr,jp,es,a,e):
 need(len(jp)==len(es),'turn mismatch')
 need(not control_sequence(''.join(l for _,ls in jp+es for l in ls)),'controls')
 p=0;out=[];review=False
 for (_,ls),(_,txt) in zip(jp,es):
  g=rr[p:p+len(ls)];p+=len(ls);need(g and txt,'empty turn')
  gg=groups(body,g)
  if len(gg)==1:ts=[' '.join(txt)]
  else:
   need(len(gg)==len(txt),'opaque split needs editorial alignment')
   ts=txt;review=True
  for x,t in zip(gg,ts):
   need(all(y[2].strip() for y in x),'blank')
   z=x[-1][1];term=body[z] if z<len(body) else -1
   need(term in (2,3,9,10,11),'unknown terminal')
   pg=paginate(t,a,e)
   if term not in (2,3):need(len(pg)==page_count(body,x),'special page count')
   out.append(span(body,x,pg))
 need(p==len(rr),'unconsumed rows')
 return out,review
def bind_controls(body,rr,jp,es):
 # Preserve exact CP932 source bytes and offset for each control occurrence.
 # Do not interpret its semantics, expand its value or render it yet.
 need(len(jp)==len(es),'turn mismatch')
 p=0;out=[]
 for ti,((_,ls),(_,txt)) in enumerate(zip(jp,es)):
  g=rr[p:p+len(ls)];p+=len(ls);src=[]
  for a,z,s in g:
   pos=a+1
   for c in s:
    b=c.encode('cp932')
    need(body[pos:pos+len(b)]==b,'native token byte mismatch')
    if c in CONTROLS:src.append({'symbol':c,'offset':pos,'hex':b.hex()})
    pos+=len(b)
   need(pos==z-1,'native token row end')
  target=' '.join(txt)
  need([x['symbol'] for x in src]==control_sequence(target),'control sequence mismatch')
  tokens=[];cur=0;i=0
  # The master's [￥] form is an editorial spelling for the same source
  # marker. Record the exact representation; never silently drop brackets.
  for m in re.finditer(r'\[[＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×]\]|[＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×]',target):
   if m.start()>cur:tokens.append({'text':target[cur:m.start()]})
   x=src[i];need(x['symbol'] in m[0],'token ordering')
   tokens.append({'native':x,'editorial':m[0]});i+=1;cur=m.end()
  if cur<len(target):tokens.append({'text':target[cur:]})
  need(i==len(src) and ''.join(x.get('text',x.get('editorial','')) for x in tokens)==target,'token text loss')
  if src:out.append({'turn':ti,'tokens':tokens})
 need(p==len(rr),'control inventory')
 return out
def dispatch(body,plan,offset):
 """Reference hook contract: lookup exact record + cursor; unknown => no override.
 Return translated pages and original resume cursor, not a modified game.
 """
 if sha(body)!=plan['record_sha256']:return None
 hit=[s for s in plan['spans'] if s['start']==offset]
 if len(hit)!=1:return None
 s=hit[0]
 if not 0<=s['start']<s['end']<=len(body) or sha(body[s['start']:s['end']])!=s['source_sha256']:return None
 return {'kind':s['kind'],'pages':s['pages'],'resume':s['end'],'terminal':s['terminal']}
def reference_replay(body,plan,a,e):
 # Exercise the substitution contract; no claim of native MIPS execution.
 # Non-dialogue bytes must be identical, including every branch action.
 restored=bytearray();simulated=bytearray();cursor=0
 for s in plan['spans']:
  x,z=s['start'],s['end'];need(cursor<=x<z<=len(body),'overlapping span')
  hit=dispatch(body,plan,x);need(hit is not None and hit['resume']==z,'dispatch mismatch')
  gap=body[cursor:x];restored.extend(gap);simulated.extend(gap)
  if hit['kind']=='option':
   t=hit['pages'][0][0];new=b'\x01'+b''.join(c.encode('cp932') if c in '・→←' else e(c) for c in t)+b'\0'
  else:
   new=b'\x02'.join(b''.join(b'\x01'+e(l)+b'\0' for l in pg) for pg in hit['pages'])
  simulated.extend(new);restored.extend(body[x:z]);cursor=z
 restored.extend(body[cursor:]);simulated.extend(body[cursor:])
 need(bytes(restored)==body,'nontext reconstruction')
 # Independent reverse extraction verifies that every copied opaque region
 # is present unchanged in the proposed replacement stream.
 cur=outpos=0
 for s in plan['spans']:
  x,z=s['start'],s['end'];g=body[cur:x];need(simulated[outpos:outpos+len(g)]==g,'opaque bytes altered');outpos+=len(g)
  pg=s['pages']
  if s['kind']=='option':
   t=pg[0][0];outpos+=2+sum(len(c.encode('cp932') if c in '・→←' else e(c)) for c in t)
  else:outpos+=sum(2+len(e(l)) for p in pg for l in p)+len(pg)-1
  cur=z
 need(simulated[outpos:]==body[cur:],'terminal bytes altered')
 return sha(simulated)
def analyze(master,inventory,base,variants,a,e):
 entries=[(s['id'],r) for s in master['narrative']['sections'] for r in s['entries']]
 need(len(entries)==1704,'master inventory')
 labels={l for _,r in entries for l in r[6].splitlines() if l.endswith('：')}
 freq=collections.Counter(m[1] for _,r in entries for l in r[7].strip().splitlines() if (m:=LABEL.match(l)))
 known={l for l,c in freq.items() if c>=2 and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
 prior={tuple(x['key']):x for x in inventory['entries']}
 need(len(prior)==1704 and sum(x['rc08_state']=='inserted_static' for x in prior.values())==1035,'RC08 inventory')
 out=[]
 for s,r in entries:
  key=(s,*r[:4]);q=prior[key]
  if q['rc08_state']=='inserted_static':continue
  row={'key':list(key),'rc08_reason':q['rc08_reason'],'status':'blocked','runtime_certified':False};out.append(row)
  try:
   ev,n,i,o=r[:4];source=variants[0]['talk'] if s.startswith('DLC') else base[n];ev0,off,body=source[int(i)]
   need((ev0,off)==(int(ev),int(o,16)),'native key mismatch')
   row['record_sha256']=sha(body)
   rr=native_rows(body);j=jp_turns(r[6],labels);es=es_turns(r[7],len(j),known)
   need([x[2] for x in rr]==[l for _,ls in j for l in ls],'row mismatch')
   row['native_rows']=len(rr);row['jp_turns']=len(j);row['es_turns']=len(es)
   row['opaque_gaps']=[{'start':x[1],'end':y[0],'sha256':sha(body[x[1]:y[0]])} for x,y in zip(rr,rr[1:]) if body[x[1]:y[0]] not in (b'',b'\x02')]
   if control_sequence(r[6]+r[7]):
    row['control_bindings']=bind_controls(body,rr,j,es)
    row['status']='controls_bound_not_executable';continue
   try:sp=choice_plan(body,rr,j,es,a,e);kind='choice'
   except ValueError:
    sp,review=dialogue_plan(body,rr,j,es,a,e);kind='editorial_review' if review else 'dialogue'
   row['spans']=sp;row['status']='reference_'+kind;row['simulated_sha256']=reference_replay(body,row,a,e)
   if s.startswith('DLC'):
    row['matching_dlc_variants']=[v['range'] for v in variants if any(x[0]==ev0 and x[2]==body for x in v['talk'])]
  except (ValueError,KeyError,IndexError,UnicodeError) as ex:row['status']='blocked';row['reason']=str(ex)
 need(len(out)==669,'pending scope')
 return {'master_blob':MASTER,'rc08_integrated_static':1035,'pending_in_game':669,'counts':dict(collections.Counter(x['status'] for x in out)),'entries':out,'native_hook_installed':False,'release_allowed':False}
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('pack','start','dlc','output'):p.add_argument(n,type=Path)
 p.add_argument('--inventory',type=Path,default=RH/'v94_rc08/NARRATIVE_INTEGRATION_INVENTORY.json')
 p.add_argument('--master',type=Path,default=RH.parent/'script/master/GAME_SCRIPT_MASTER.json')
 x=p.parse_args();pack=x.pack.read_bytes();start=x.start.read_bytes()
 base,variants=originals(pack,start,x.dlc);a,e=codec(start)
 report=analyze(master_at(x.master),json.loads(x.inventory.read_text()),base,variants,a,e)
 with x.output.open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
 print(json.dumps({k:v for k,v in report.items() if k!='entries'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
