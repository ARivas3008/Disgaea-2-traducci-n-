# Local-only RC11O source replay. Never publish the generated payload JSON.
import pathlib,sys,collections,json,hashlib,struct
P=pathlib.Path
RH=P(__file__).resolve().parent.parent;iso=P(sys.argv[1]);output=P(sys.argv[2])
if output.exists():raise ValueError('new local output required')
sys.path[:0]=[str(RH/x) for x in ('v94_rc11j','v94_rc11i','v94_rc11m','v94_rc11n')]
import audit_dialogues as j
import menu_batch as m
import dynamic_probe as d
import replay as n
ac=j.ac
def need(ok,msg):
 if not ok:raise ValueError(msg)
orig,ph,sh=ac.unpack_talks(iso)
rr={name:ac.records(t) for name,t in orig.items()}
captured={}
def store(b,spans,out):
 captured[(b,ac.sha(out))]=(out,tuple(spans))
def readq(v):return json.loads((RH/v).read_text())
old=j.prev.replacement
def capture(b,spans):
 v=old(b,spans);store(b,spans,v);return v
j.prev.replacement=capture
scope=readq('v94_rc11i/PACK_NATIVE_INDEX.json')
cuts={tuple(x['key']):x for x in readq('v94_rc11j/REVIEWED_CUTS.json')}
ks={x['key'][1]:x['key'] for x in scope['entries'] if not x['menu_candidate']}
for rel in ('v94_rc11k/RC11K_CUTS.tsv','v94_rc11l/CUTS.tsv'):
 for line in (RH/rel).read_text().splitlines():
  ev,i,markers=line.split('\t');k=tuple(ks[ev]);row=cuts.setdefault(k,{'key':list(k),'cuts':{}});row['cuts'][i]=markers.split('|')
FALSE={'Conviene usar con ellos objetos especiales para senadores','Las condiciones son las siguientes','Hay tres tipos','Pero presta atención a lo siguiente','Pero debes estar preparado','Magichange ofrece tres ventajas','Es una técnica práctica','Recuerda bien esta secuencia','Hay cinco tipos','Hay seis rangos','La magia se divide en cuatro elementos','Mas deben estar preparados'}
original=j.np.es_turns
try:
 j.np.es_turns=lambda t,count,known:original(t,count,known-FALSE)
 q=j.audit(iso,scope,list(cuts.values()))
finally:j.np.es_turns=original
expect={}
for rel,field in [('v94_rc11j/QA_NATIVE.json','entries'),('v94_rc11k/QA_NATIVE.json','new_entries'),('v94_rc11l/QA_NATIVE.json','new_entries')]:
 for x in readq(rel)[field]:expect[tuple(x['key'])]=x['target_sha256']
need(len(expect)==83,'83 known narrative targets')
plans={}
def add(k,sha,kind):
 k=tuple(k);b=rr[k[2]][int(k[3])][2];target,spans=captured[(b,sha)]
 if b in plans:need(plans[b]['target']==target,'shared target conflict')
 else:plans[b]={'target':target,'spans':spans,'kind':kind,'keys':[]}
 need(plans[b]['kind']==kind,'kind conflict');plans[b]['keys'].append(k)
for x in q['rows']:
 k=tuple(x['key'])
 if k in expect:
  need(x['state']=='prepared_native_not_installed' and x['target_sha256']==expect[k],('old target mismatch',k))
  add(k,x['target_sha256'],'narrative')
need(sum(len(x['keys']) for x in plans.values())==83,'83 compiled')
print('NARRATIVE 83',flush=True)
oldm=m.replacement
def capturem(b,spans):
 v,h=oldm(b,spans);store(b,spans,v);return v,h
m.replacement=capturem
mq=m.audit(iso)[-1]
need(len(mq)==37,'37 menus')
for x in mq:add(x['key'],x['target_sha256'],'menu')
print('MENUS 37',flush=True)
dq,dp,_=d.audit(iso)
need(len(dp['medium'])==73,'73 dynamic targets')
for x in dq['medium']['entries']:add(x['key'],x['target_sha256'],'dynamic')
print('DYNAMIC 73',flush=True)
oldn=n.replace_rev
def capturen(b,spans):
 v=oldn(b,spans);store(b,spans,v);return v
n.replace_rev=capturen
nq,_,_=n.run(iso)
need(nq['prepared']==101,'101 final targets')
for x in nq['entries']:
 kind='menu' if x['mode']=='M' else 'narrative'
 add(x['key'],x['target_sha256'],kind)
print('FINAL 101',flush=True)
keys=[k for x in plans.values() for k in x['keys']]
inv=readq('v94_rc11g/NARRATIVE_INTEGRATION_INVENTORY.json')
pending={tuple(x['key']) for x in inv['entries'] if x['rc11g_state'] in ('pending_base','deferred_capacity')}
need(len(keys)==len(set(keys))==294 and set(keys)==pending,'complete pending identity')
copies=collections.defaultdict(list)
for name,rs in rr.items():
 for i,(ev,o,b) in enumerate(rs):
  if b in plans:copies[b].append((name,i,ev))
for b,v in plans.items():v['copies']=copies[b]
data=[dict(body=b.hex(),target=v['target'].hex(),spans=[[a,z,p.hex()] for a,z,p in v['spans']],kind=v['kind'],keys=v['keys'],copies=v['copies']) for b,v in plans.items()]
with output.open('x',encoding='utf-8') as f:f.write(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
need(ac.fsha(output)=='fed7d90541b238f951a66823d2623ec61f704eb53ef20c6bca8bc83e9958d0d4','local payload digest')
print('TOTAL',len(keys),len(plans),sum(len(x['copies']) for x in plans.values()),flush=True)
