"""Translate confirmed 0x32 fixed-size cartela frames; preserve every instruction and timing."""
from pathlib import Path
from collections import Counter
import re,struct,json
from fit import width
from probe_more import codes
# Canonical terminology: master V36 has Pringer X: Gō and tres grandes maestros feroces.
# Remaining narration is directly translated from the supplied JP script commands.
STATIC={
'魔界戦記ディスガイア２＋３':'Disgaea 2+3',
'やり込み天王山！　三大凶師超血戦！':'¡Duelo de tres maestros feroces!',
'───そして、戦いは三日三晩続いた───':'Lucharon tres días y tres noches...',
'おしまい':'Fin',
'良い子の皆さんへ':'A los niños:',
'ゲームソフトは煮込んではいけません。':'No hiervan el juego.',
'くれぐれもご注意ください。':'Tengan mucho cuidado.',
}
ANIM={
'魔界暦　某年　某月　某日　某時刻':'Era demoníaca: fecha y hora X',
'なんとなく集まった史上最高の頭脳と':'Genios sin par reunidos por azar',
'魔力と技術がおもむろに生み出した':'con magia y técnica, crearon',
'歴史的スペクタクル超大作！！':'¡una gran epopeya histórica!',
'その作品がついに秘密のベールを':'Por fin, aquel prodigio iba a',
'脱ごうとしていた───':'revelar su secreto...',
'その真の最凶キャラの名は───':'El más temible se llamaba...',
'『プリニガーＸ・轟（ゴー）』！！':'¡¡Pringer X: Gō!!',
'こうして、アデルたちの戦いは':'Así, Adell y sus compañeros',
'全宇宙で最強の敵を倒すことに成功した。':'vencieron al más fuerte del cosmos.',
'名実共に、アデルたちこそが':'Adell y los suyos eran ya',
'宇宙最強の戦士となったのだ。':'los más fuertes del cosmos.',
'しかし、戦いは終わらない……':'Pero la lucha no termina...',
'なぜなら、そのうち必ずや':'Pues tarde o temprano,',
'さらなる強敵があらわれるのが':'surgirá otro más fuerte',
'お約束というものだからだ！！':'¡como manda la tradición!',
}
def encode(t):
 return b''.join(bytes([ord(c)]) if ord(c)<127 else bytes([0xf0,codes[c]]) for c in t)
def scan(raw):
 for m in re.finditer(b'2',raw):
  i=m.start()
  if i+2>=len(raw):continue
  n=raw[i+1]
  if not 3<=n<=121 or n%2!=1:continue
  q=raw[i+2:i+2+n]
  if len(q)!=n or q[-1]!=0 or 0 in q[:-1]:continue
  try:t=q[:-1].decode('cp932')
  except UnicodeDecodeError:continue
  if len(t)*2!=len(q)-1:continue
  yield i,n,t
def resolve(s,cap,caps):
 if s in STATIC:return STATIC[s],s,False
 if s in ANIM:return ANIM[s],s,True
 matches=[x for x in ANIM if x.startswith(s) and cap in caps[x]]
 assert len(matches)==1,(repr(s),matches)
 full=matches[0];es=ANIM[full]
 count=max(1,round(len(es)*len(s)/len(full)))
 return es[:count],full,True
def padding(n,k):
 return b'\x81\x40'*k+b' '*(n-2*k)
def options(p,cap,e):
 rem=cap-len(p);assert rem>=0,(p,cap)
 return [(abs(width(e,p+padding(rem,k))),k) for k in range(rem//2+1)]
def convert(raw,e):
 candidates=list(scan(raw));assert len(candidates) in (397,403),len(candidates)
 # Strict inventory: all nonblank strings must be exact static lines or true prefixes of
 # known complete lines. No guessed replacement of other binary opcodes.
 caps={key:{n-1 for i,n,t in candidates if t.strip()==key} for key in ANIM}
 assert all(caps.values())
 resolved=[]
 for i,n,t in candidates:
  s=t.strip()
  if not s:continue
  cap=n-1;es,key,anim=resolve(s,cap,caps);p=encode(es)
  assert len(p)<=cap,(key,es,len(p),cap)
  resolved.append((i,n,t,s,es,key,anim,p))
 # Maintain near-constant padded width for all progressive rows of a given capacity.
 targets={}
 for i,n,t,s,es,key,anim,p in resolved:
  if anim:targets.setdefault(n-1,[]).append(options(p,n-1,e))
 target={cap:min(range(100,330),key=lambda q:(max(min(abs(w-q) for w,k in o) for o in oo),sum(min(abs(w-q) for w,k in o) for o in oo),-q)) for cap,oo in targets.items()}
 out=bytearray(raw);logs=[]
 for i,n,t,s,es,key,anim,p in resolved:
  cap=n-1;rem=cap-len(p)
  if anim:
   w,k=min(options(p,cap,e),key=lambda wk:(abs(wk[0]-target[cap]),-wk[1]))
   payload=p+padding(rem,k);err=abs(w-target[cap])
  else:
   # Static centered titles retain the original left/right padding tendency;
   # both the translated text and the fixed native slot are kept within capacity.
   pad=padding(rem,0);left=rem//2
   if t.startswith('\u3000') and not t.endswith('\u3000'):left=rem
   payload=pad[:left]+p+pad[left:];err=0
  assert len(payload)==cap and 0 not in payload and raw[i]==0x32 and raw[i+1]==n and raw[i+2+cap]==0
  out[i+2:i+2+cap]=payload
  logs.append({'offset':i,'length':cap,'source_line':key,'frame_chars':len(s),'rendered_chars':len(es),'width':width(e,p),'padding_width_error':err,'progressive':anim})
 # Check all opcode and sentinel bytes, and all data outside the bounded payloads.
 pos=0
 for i,n,*_ in resolved:
  assert raw[pos:i+2]==out[pos:i+2] and raw[i+1+n]==out[i+1+n]==0
  pos=i+2+n
 assert raw[pos:]==out[pos:] and len(out)==len(raw)
 # Re-scan for any remaining CP932 Japanese physical commands: only all-blank or
 # all-fullwidth ASCII fillers can match the generic scan after replacement.
 remaining=[(i,n,t) for i,n,t in scan(out) if t.strip() and any(0x3040<=ord(c)<=0x9fff for c in t)]
 assert not remaining,remaining[:10]
 count=Counter(x['source_line'] for x in logs)
 assert set(count)==(set(STATIC)|set(ANIM) if len(candidates)==403 else (set(STATIC)-{'良い子の皆さんへ','ゲームソフトは煮込んではいけません。','くれぐれもご注意ください。'})|set(ANIM))
 return bytes(out),{'commands_scanned':len(candidates),'commands_translated':len(logs),'distinct_final_lines':len(count),'counts':dict(count),'target_width_by_slot':target,'max_width_error':max(x['padding_width_error'] for x in logs),'max_visible_width':max(x['width'] for x in logs),'details':logs}
if __name__=='__main__':
 p=Path(__file__).resolve().parent;e=(p/'EBOOT_AB.bin').read_bytes()
 for path in [p/'ISO_script.dat',*sorted(p.glob('*.script'))]:
  dst,qa=convert(path.read_bytes(),e);print(path.name,{k:v for k,v in qa.items() if k not in ('counts','details')})
