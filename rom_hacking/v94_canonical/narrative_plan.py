#!/usr/bin/env python3
"""Conservative master-to-native plan; no guessed control or speaker boundaries."""
import collections,hashlib,json,re,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent;RH=HERE.parent;ROOT=RH.parent
MASTER_BLOB='95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45'
CONTROLS=set('＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×')
LABEL=re.compile(r'^([^:：]{1,80})[:：]\s*(.*)$')
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def pinned(path,blob):
 b=path.read_bytes();need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob,'Source blob mismatch: '+str(path));return json.loads(b)
def fnv(s):
 h=2166136261
 for c in s:h=((h^ord(c))*16777619)&0xffffffff
 return f'{h:08x}'
def jp_turns(t,labels):
 turns=[];cur=None
 for l in t.strip().splitlines():
  if not l:continue
  if l in labels:cur=[l,[]];turns.append(cur)
  else:
   if cur is None:cur=['',[]];turns.append(cur)
   cur[1].append(l)
 return turns
def es_turns(t,n,known):
 turns=[];cur=None
 for i,l in enumerate(x for x in t.strip().splitlines() if x.strip()):
  m=LABEL.match(l)
  if m and (m[1] in known or m[1].startswith('Interlocutor no identificado') or (i==0 and n==1 and not any(x in m[1] for x in '【】!?¿¡.«»…') and len(m[1].split())<=12)):
   cur=[m[1],[]];turns.append(cur)
   if m[2]:cur[1].append(m[2])
  else:
   if cur is None:cur=['',[]];turns.append(cur)
   cur[1].append(l)
 return turns
def native_rows(old):
 rows=[]
 for mt in re.finditer(rb'\x01([^\x00\x01-\x1f]+)\x00',old):
  try:s=mt[1].decode('cp932')
  except UnicodeDecodeError:continue
  rows.append((mt.start(),mt.end(),s))
 return rows
def jp_bytes(lines):return b''.join(b'\x01'+l.encode('cp932')+b'\0' for l in lines)
def historical(master,lookup):
 # Exact P05 group boundaries and RC06 approved editorial override.
 plans={};p=pinned(RH/'v92_p05_event101/EVENT101_PLAN.json','7f701d7b97b9bde0630e3bd44d7778bb98e424f1');key=('CMP02','101','talk01_jp.dat','920','0x29CEB');e=lookup[key]
 turns=lambda t:[s.split('\n')[1:] for s in t.strip().split('\n\n')]
 jp,es=turns(e[6]),turns(e[7]);need(len(jp)==len(es)==22,'101 turns')
 for i in range(22):
  g=[g for g in p['groups'] if g['turn']==i];need([l for x in g for l in x['jp']]==jp[i] and ' '.join(x['es'] for x in g)==' '.join(es[i]),'101 master mismatch')
 override=json.loads((RH/'v94_rc06/EDITORIAL_OVERRIDE.json').read_text())['changes'];need(len(override)==1 and override[0]['old_es']==p['groups'][0]['es'],'RC06 overlay');p['groups'][0]['es']=override[0]['new_es']
 plans[key]=('pinned_101',[(g['offset'],g['jp'],g['es'],g['terminal']) for g in p['groups']])
 # P07A + later C11 recovery: keep native blank 0B group unchanged, translate its following exact join message.
 q=pinned(RH/'v92_p07_a/QA.json','02e3079be93d982a7214bf6e8cd2bc21ad14aa86')
 for s in q['events']:
  key=(s['section'],str(s['event']),'talk01_jp.dat',str(s['record']),s['offset']);e=lookup[key]
  jp=[l for t in turns(e[6]) for l in t];es=' '.join(l for t in turns(e[7]) for l in t);need(fnv('\n'.join(jp))==s['jp_fnv'] and fnv(es)==s['es_fnv'],'P07A master fingerprints')
  words=es.split(' ');i=j=0;groups=[]
  for a,b,o,term in s['groups']:
   l=jp[i:i+a];t=' '.join(words[j:j+b]);i+=a;j+=b
   if not t:
    need(term==11 and all(not v.strip() for v in l),'Untranslated nonblank P07A');continue
   groups.append((o,l,t,term))
  need(i==len(jp) and j==len(words),'P07A full source coverage');plans[key]=('pinned_102_103',groups)
 # Explicit previously reviewed C09/C10 scene alignments. Choices remain separately blocked.
 for path,blob in [(RH/'v92_c09_c10/PLAN.json',None),(RH/'v92_c09_c10/START_PLAN.json',None)]:
  q=json.loads(path.read_text());need(q['master_blob']==MASTER_BLOB,'Historical plan master')
  for r in q['entries']:
   if r['type']!='scene':continue
   key=tuple(str(r[x]) for x in ('section','event','resource','record','offset'))
   if key not in lookup or key in plans:continue
   # Match complete editorial flattened JP and ES after removing only exact speaker headers in this plan.
   plans[key]=('historical_scene',[(None,g['jp'],g['es'],None) for g in r['groups']])
 return plans

def make(master,native,pager,advance,encode):
 allrows=[(s['id'],e) for s in master['narrative']['sections'] for e in s['entries']];lookup={(s,*e[:4]):e for s,e in allrows};need(len(lookup)==1704,'Master inventory')
 labels={l for _,e in allrows for l in e[6].splitlines() if l.endswith('：')};freq=collections.Counter(m[1] for _,e in allrows for l in e[7].strip().splitlines() if (m:=LABEL.match(l)))
 known={l for l,c in freq.items() if c>=2 and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
 special=historical(master,lookup);plans=[];ledger=[]
 def layout(t):
  need(not (set(t)&CONTROLS),'dynamic controls');return pager(t,340,101,advance,encode)
 for s,e in allrows:
  key=(s,*e[:4]);ev,n,i,off=e[:4];row={'key':list(key),'status':'pending','reason':None};ledger.append(row)
  if s.startswith('DLC'):row.update(status='blocked',reason='DLC original unavailable');continue
  try:
   ev0,offset,old=native[n][int(i)];need((ev0,offset)==(int(ev),int(off,16)),'native key mismatch')
   rows=native_rows(old);spans=[];jp=jp_turns(e[6],labels);es=es_turns(e[7],len(jp),known)
   need(not(set(e[6]+e[7])&CONTROLS),'dynamic controls')
   if key in special:
    method,gs=special[key];cur=0
    if method=='historical_scene':
     need([l for _,ls,_,_ in gs for l in ls]==[l for _,ls in jp for l in ls],'historical JP coverage')
     need(' '.join(t for _,_,t,_ in gs)==' '.join(l for _,ls in es for l in ls),'historical ES coverage')
    for o,ls,t,term in gs:
     b=jp_bytes(ls)
     if o is None:need(old.count(b)==1,'historical source ambiguous');o=old.index(b)
     z=o+len(b);need(o>=cur and old[o:z]==b and z<len(old),'historical native span')
     actual=old[z];need(term is None or term==actual,'historical terminal mismatch');need(actual in (2,3,11),'historical terminal');pages=layout(t);need(actual!=11 or len(pages)==1,'special page count');spans.append((o,z,pages));cur=z
   else:
    method='exact_native_turns';need(len(jp)==len(es),'editorial turn mismatch')
    need([x[2] for x in rows]==[l for _,ls in jp for l in ls],'full native row inventory mismatch')
    k=0
    for (_,ls),(_,txt) in zip(jp,es):
     need(bool(ls) and bool(txt),'empty turn');g=rows[k:k+len(ls)];k+=len(ls)
     need(all(old[x[1]:y[0]] in (b'',b'\x02') for x,y in zip(g,g[1:])),'opaque native boundary')
     o,z=g[0][0],g[-1][1];term=old[z] if z<len(old) else -1
     need(term in (2,3),'unsupported native terminal '+str(term));need(all(x.strip() for x in ls),'native blank filler')
     pages=layout(' '.join(txt));spans.append((o,z,pages))
    need(k==len(rows),'unconsumed native rows')
   need(spans and all(x[1]<=y[0] for x,y in zip(spans,spans[1:])),'overlapping source spans')
   plans.append({'key':list(key),'method':method,'original_sha256':sha(old),'spans':spans});row.update(status='candidate',method=method)
  except (ValueError,KeyError,IndexError,UnicodeError) as ex:row.update(status='blocked',reason=str(ex))
 return plans,ledger
