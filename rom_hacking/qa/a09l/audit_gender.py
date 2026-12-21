import sys, pathlib
sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent / 'a09j'))
from fix_narrative import *
BANK=0x392800;N=10640
codes={c:0x5c+i+(0x5c+i>=0x7f) for i,c in enumerate(string.printable[:95]) if 32<=ord(c)<=126}
codes.update({c:0x40+i for i,c in enumerate('áéíóúÁÉÍÓÚñÑüÜäàìùāō')});codes.update({c:0x54+i for i,c in enumerate('¡¿«»º—·–')});inv={v:k for k,v in codes.items()}
def decode_payload(b):
 return re.sub(rb'\xf0(.)',lambda x:inv.get(x[1][0],'?').encode('utf8'),b).decode('utf8','replace')
def decode(b,e):
 if b[:3]==b'\x01\x7f\x1a':
  i=sum((v-32)*95**(2-j) for j,v in enumerate(b[3:6]));return decode_payload(e[BANK+i*128+3:BANK+(i+1)*128].split(b'\0')[0]),i
 return decode_payload(b[1:-1]),None
def jt(b):return ' '.join(x[0][1:-1].decode('cp932','replace') for x in ROW.finditer(b))
def main():
 with open('A09K.iso','rb') as f,open('../JP.iso','rb') as jf,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m,mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ) as j:
  t,s,p,r,read=unpack_iso(m);_,_,_,jr,_=unpack_iso(j);e=read('/PSP_GAME/SYSDIR/EBOOT.BIN')
  found=C.defaultdict(list)
  for n,rs in r.items():
   for k,(ev,off,b) in enumerate(rs):
    pp=parts(b);pj=parts(jr[n][k][2]);assert ev==jr[n][k][0]
    for a,span in enumerate(pp[1::2]):
     rows=[decode(x[0],e) for x in ROW.finditer(span)]
     txt=' '.join(x[0] for x in rows)
     if re.search(r'directora|pero, mujer|dispuesta a todo',txt,re.I):
      jtext=jt(pj[2*a+1]) if len(pj)==len(pp) else 'MISMATCH'
      found[(ev,txt,jtext,tuple(i for x,i in rows))].append((n,k))
  for (ev,txt,jtext,ids),refs in sorted(found.items()):
   print(ev,ids,refs[0],len(refs),'\n ES:',txt,'\n JP:',jtext)
if __name__=='__main__':main()
