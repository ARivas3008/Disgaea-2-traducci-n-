from probe import *
from native_b import *
from probe_more import ROW,inv
from fit import width as awidth
from pathlib import Path
P=Path(__file__).resolve().parent
R=P.parent
def recs(b):
 n,m=struct.unpack_from('<II',b);assert n==m;h=8+n*32
 os=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(n)]+[len(b)-h]
 return [(struct.unpack_from('<I',b,12+i*32)[0],b[h+os[i]:h+os[i+1]]) for i in range(n)]
def runs(rb):
 prev=-1;group=[]
 for m in ROW.finditer(rb):
  if m.start()!=prev:
   if group:yield group
   group=[]
  group.append(m);prev=m.end()
 if group:yield group
def token_width(fnt,ftd,b):
 w=0
 for i in range(0,len(b),2):
  a,x=b[i:i+2]
  if a!=0xf0 or x not in inv:return None
  q=0x2360+x
  g=struct.unpack_from('<H',fnt,q*2)[0];a=15-(struct.unpack_from('<H',ftd,q*2)[0]>>8)
  if not(g and 0<a<=15):return None
  w+=a
 return w
def decode(b):
 if len(b)%2 or any(b[i]!=0xf0 or b[i+1] not in inv for i in range(0,len(b),2)):return None
 return ''.join(inv[x] for x in b[1::2])
def main():
 with open(P/'JP.iso','rb') as f,open(next(R.glob('library-read-*/*A09AA*.xdelta')),'rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  v=Virtual(d,s);t=v.tree();read=lambda p:v.read(*t[p]);e=read('/PSP_GAME/SYSDIR/EBOOT.BIN');m=dict(start(dec(read('/PSP_GAME/USRDIR/START_JP.LZS'))));ft=m['fontB.ftd'];fn=m['fontB.fnt']
  print('ASCII sample',awidth(e,b'No hace falta todo esto. Con que yo encuentre'))
  data=[(k,b) for k,b in {**m,**dict(nis(read('/PSP_GAME/USRDIR/SCRIPTPACK.DAT')))}.items() if k.startswith('talk') and k.endswith('.dat')]
  data += [('DLC', (P/'DL_JP_00.EDAT.talk').read_bytes())]
  for title,bb in data:
   wc=collections.Counter();inline=[];banks=[];pg=[]
   for i,(ev,b) in enumerate(recs(bb)):
    for run in runs(b):
     rr=[x[0][1:-1] for x in run]
     if all(len(x)%2==0 and decode(x) is not None for x in rr):
      ws=[token_width(fn,ft,x) for x in rr]
      if all(x is not None for x in ws):
       wc['inline']+=len(rr);inline.extend((w,i,ev,decode(r)) for w,r in zip(ws,rr)); 
       if len(rr) in (2,3):pg.append((max(ws),ws,i,ev,[decode(x) for x in rr]))
     if all(x.startswith(b'\x7f\x1a') and len(x)==5 for x in rr):
      ids=[sum((x-32)*95**(2-j) for j,x in enumerate(r[2:])) for r in rr]
      lines=[e[0x392800+ix*128+3:0x392800+(ix+1)*128].split(b'\0')[0] for ix in ids]
      ws=[awidth(e,x) for x in lines];wc['bank']+=len(rr);banks.extend((w,i,ev,ix,x) for w,ix,x in zip(ws,ids,lines))
   print(title,dict(wc),'max inline',max((x[0] for x in inline),default=0),'max bank',max((x[0] for x in banks),default=0),'over inline 350',sum(x[0]>350 for x in inline),'over bank 350',sum(x[0]>350 for x in banks))
   if title=='DLC':
    for x in sorted(pg,reverse=True)[:20]:print('pg',x)
    for x in sorted(banks,reverse=True)[:12]: print('bank',x)
if __name__=='__main__':main()
