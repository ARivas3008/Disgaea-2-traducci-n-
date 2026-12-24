"""Conservative source-preserving DLC reflow. Never crosses a speaker or timing command."""
from pag_probe import *
from fix_vote import exact_encode
from make_recovery_v import build
import itertools,json
from collections import Counter
def apply(a,d):return b''.join(d[db:db+n] if sb is None else a[sb:sb+n] for _,n,db,sb in spans(d))
sha=lambda b:hashlib.sha256(b).hexdigest()
SP=b'\xf0\xbb'
def balance(rr,fn,ft):
 # Every input line is a printable F0 string; preserve exactly all tokens
 # after treating the existing structural line delimiters as spaces.
 if not all(r and decode(r) is not None and not r.startswith(SP) and not r.endswith(SP) for r in rr):return None
 ww=[token_width(fn,ft,r) for r in rr]
 if any(x is None for x in ww):return None
 # Orphaned last line with a long preceding line, not a separate sentence.
 # No punctuation ending previous line (intentional pause/utterance).
 if len(rr) not in (3,4) or ww[-1]>100 or ww[-2]<220 or decode(rr[-2]).endswith(('.', '!', '?','…',';',':')):return None
 words=SP.join(rr).split(SP)
 if any(not w for w in words):return None
 w=[token_width(fn,ft,x) for x in words];space=token_width(fn,ft,SP)
 if len(words)<len(rr):return None
 oldrange=max(ww)-min(ww);best=None
 # Prefer balanced visible width; do not split a word or add/remove any text.
 for cuts in itertools.combinations(range(1,len(words)),len(rr)-1):
  starts=(0,)+cuts;ends=cuts+(len(words),)
  ws=[sum(w[a:b])+space*(b-a-1) for a,b in zip(starts,ends)]
  if max(ws)>330 or min(ws)<145 or max(ws)-min(ws)>oldrange-50:continue
  # Prefer natural clause boundaries and keep final row slightly shorter.
  score=(max(ws)-min(ws),sum((v-sum(ws)/len(ws))**2 for v in ws))
  if best is None or score<best[0]:best=(score,[SP.join(words[a:b]) for a,b in zip(starts,ends)],ws)
 if best is None:return None
 _,rs,ws=best
 assert SP.join(rr)==SP.join(rs) and sum(map(len,rr))==sum(map(len,rs))
 return rs,ww,ws
def reflow(talk,fn,ft):
 rr=recs(talk);head=8+32*len(rr);out=bytearray(talk);log=[]
 for i,(ev,rb) in enumerate(rr):
  pos=head+struct.unpack_from('<I',talk,8+32*i)[0];runs0=list(runs(rb))
  # Two groups separated exactly by page-advance command 02: only address
  # a near-empty second page with no intervening voice/speaker/timing command.
  used=set()
  for j in range(len(runs0)-1):
   a,b=runs0[j:j+2]
   if j in used or len(a)!=3 or len(b)!=1 or rb[a[-1].end():b[0].start()]!=b'\x02':continue
   rows=a+b;rr0=[x[0][1:-1] for x in rows];res=balance(rr0,fn,ft)
   if res is None:continue
   rs,ww,ws=res
   new=b''.join(b'\x01'+r+b'\0'+(b'\x02' if k==2 else b'') for k,r in enumerate(rs));lo=rows[0].start();hi=rows[-1].end();assert len(new)==hi-lo
   out[pos+lo:pos+hi]=new;used.update((j,j+1));log.append({'record':i,'event':ev,'offset':lo,'type':'page_orphan','before_widths':ww,'after_widths':ws})
  for j,rows in enumerate(runs0):
   if j in used or len(rows)!=3:continue
   rr0=[x[0][1:-1] for x in rows];res=balance(rr0,fn,ft)
   if res is None:continue
   rs,ww,ws=res;new=b''.join(b'\x01'+r+b'\0' for r in rs);lo=rows[0].start();hi=rows[-1].end();assert len(new)==hi-lo
   out[pos+lo:pos+hi]=new;log.append({'record':i,'event':ev,'offset':lo,'type':'line_orphan','before_widths':ww,'after_widths':ws})
 assert len(out)==len(talk) and out[:head]==talk[:head]
 return bytes(out),log
def fix_dlc(a,fn,ft):
 members=dict(nis(a));blob=members['start_jp.lzs'];raw=dec(blob);ss=dict(start(raw));talk=ss['talk00.dat'];new,log=reflow(talk,fn,ft)
 assert log and raw.count(talk)==1
 pos=raw.index(talk);newraw=raw[:pos]+new+raw[pos+len(talk):];assert dict(start(newraw))=={**ss,'talk00.dat':new}
 fix=exact_encode(blob,newraw);assert a.count(blob)==1;pos=a.index(blob);dst=a[:pos]+fix+a[pos+len(blob):]
 assert len(dst)==len(a) and dict(nis(dst))=={**members,'start_jp.lzs':fix}
 return dst,log
def main(out):
 with open(P/'JP.iso','rb') as f,open(next(R.glob('library-read-*/*A09AA*.xdelta')),'rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  v=Virtual(d,s);t=v.tree();read=lambda p:v.read(*t[p]);st=dict(start(dec(read('/PSP_GAME/USRDIR/START_JP.LZS'))));fn,ft=st['fontB.fnt'],st['fontB.ftd']
  for p in sorted(P.glob('*.talk')):
   _,log=reflow(p.read_bytes(),fn,ft);print(p.name,len(log),Counter(x['type'] for x in log),flush=True)
  if out=='probe':return
  A=zipfile.ZipFile(next((R/'inputs').glob('*A09M*.zip')));X=zipfile.ZipFile(next(R.glob('library-read-*/*A09X*.zip')));man=json.loads(X.read('MANIFIESTO.json'));cache={};report={'base':'A09M; incorporates A09X, plus conservative orphan reflow','runtime_certified':False,'entries':[]}
  with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
   for ent in man['entries']:
    base=A.read(ent['file']);assert sha(base)==ent['source_sha256'];key=sha(base)
    if key not in cache:
     dd=X.read(ent['patch']);assert sha(dd)==ent['patch_sha256'];old=apply(base,dd);assert sha(old)==ent['target_sha256']
     dst,log=fix_dlc(old,fn,ft);delta=bytes(build(base,dst));assert apply(base,delta)==dst
     name=ent['patch'];z.writestr(name,delta);cache[key]={**ent,'patch':name,'patch_sha256':sha(delta),'target_sha256':sha(dst),'previous_target_sha256':sha(old),'reflow':log,'audio_and_other_members_unchanged':True}
     print('verified',ent['file'],len(log),Counter(x['type'] for x in log),len(delta),flush=True)
    report['entries'].append({**cache[key],'file':ent['file']})
   z.writestr('MANIFIESTO.json',json.dumps(report,indent=2,ensure_ascii=False));z.writestr('LEEME.txt','Aplicar sobre los 18 EDAT A09M exactos (no sobre A09X ni originales), segun MANIFIESTO. Conserva A09X, reequilibra lineas/paginas huerfanas sin cambiar texto, comandos, voces ni audio. Prueba estructural; falta prueba en PPSSPP.')
  with zipfile.ZipFile(out) as z:assert z.testzip() is None
  (P/'QA_DLC_AB.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main(sys.argv[1])
