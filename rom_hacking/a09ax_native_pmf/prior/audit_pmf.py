from pathlib import Path
from collections import Counter
import sys,struct
def parse(z):
 q=14+(z[13]&7)
 while q+6<=2048 and z[q:q+3]==b'\0\0\1':
  t=z[q+3];n=int.from_bytes(z[q+4:q+6],'big')
  if q+6+n>2048:raise ValueError((q,t,n))
  yield q,t,n
  q+=6+n
 if q!=2048:raise ValueError(('end',q))
def getgroups(s):
 groups=[];fr=0
 for i,z in enumerate(s[1:],1):
  if z[14:18]==b'\0\0\1\xbb':
   packets=list(parse(z));q,t,n=next(x for x in packets if x[1]==191);h=z[q+6:q+6+n];cnt=int.from_bytes(h[16:18],'big');sizes=[int.from_bytes(h[18+4*j:22+4*j],'big')&0x7fffff for j in range(cnt)]
   groups.append(dict(i=i,frame=fr,n=cnt,bf=q,bl=n,sizes=sizes));fr+=cnt
 for g,e in zip(groups,groups[1:]+[dict(i=len(s))]):
  g['end']=e['i'];g['slots']=[];g['orgsize']=0
  for i in range(g['i'],g['end']):
   z=s[i];packets=list(parse(z))
   for q,t,n in packets:
    if t==224:g['slots'].append((i,q));g['orgsize']+=n-3-z[q+8]
  assert g['orgsize']==sum(g['sizes']),(g['frame'],g['orgsize'],sum(g['sizes']))
 return groups,fr
if __name__=='__main__':
 for f in sorted(Path(sys.argv[1]).glob('*.PMF')):
  b=f.read_bytes();s=[b[i:i+2048] for i in range(0,len(b),2048)]
  try:
   g,fr=getgroups(s);first=Counter((s[i][q+7],s[i][q+8]) for a in g for i,q in a['slots'][:1]);multi=Counter(tuple(t for q,t,n in parse(z)) for z in s[1:]);print(f.name,len(g),fr,'first',first,'packs',multi)
  except Exception as e:print(f.name,'ERROR',e)

