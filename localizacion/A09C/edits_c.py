from pathlib import Path
import struct,json,hashlib,mmap,sys,subprocess
from native_b import dec,start,lzs_replay
P=Path(__file__).resolve().parent
EB,EL,BIAS=859052032,3745216,0x8803fac
SO,SD=511639552,52920
MO,ML=375390208,15771648
def sha(b):return hashlib.sha256(b).hexdigest()
def parse(b):
 p=8;r=[]
 for i in range(1105):
  q=b.index(0,p);assert b[q:q+2]==b'\0\0';r.append(b[p:q]);p=q+2
 assert not any(b[p:]);return r
def pad(s,target):
 z=bytearray(s[:16]);i=16;pos=0;m=s[12];extra=target-len(s);raw=dec(s)
 while i<len(s):
  st=i;x=s[i];i+=1
  if x!=m:n=1
  else:
   d=s[i];i+=1
   if d==m:n=1
   else:
    n=s[i];i+=1
    if n>=4 and extra:
     v=raw[pos];cost=2 if v==m else 1
     if cost<=extra:
      z.extend([v]*cost);z.extend((m,d,n-1));extra-=cost;pos+=n;continue
  z.extend(s[st:i]);pos+=n
 assert extra==0
 struct.pack_into('<I',z,8,len(z)-4);assert len(z)==target and dec(z)==raw
 return bytes(z)
def main():
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
  assert sha(iso)=='ffed31f8f4fcca3a75f2edae718c94d3bf9235f1dcb4ff7fe07cff0158d6e421'
  e=bytearray(iso[EB:EB+EL]);patches=[];insts=[]
  def patch(o,b):
   name=f'patch_{o}.bin';(P/name).write_bytes(b);patches.append([o,name])
  def imm(a,old,new,reason):
   o=a-BIAS;v=struct.unpack_from('<I',e,o)[0];assert v&65535==old and v>>26==9,(hex(a),hex(v),old)
   w=(v&0xffff0000)|new;struct.pack_into('<I',e,o,w);insts.append(dict(va=hex(a),before=hex(v),after=hex(w),reason=reason))
  # Both rows use the same baselines. DAÑO white capital extent 12/18 * 28 = TOTAL 14/18 * 24.
  imm(0x088d6180,236,231,'DAÑO baseline, raised 5 px')
  imm(0x088d618c,24,28,'DAÑO scale compensates tilde; white capitals match TOTAL')
  for a,old,new in [(0x894a774,229,273),(0x894a794,223,267),(0x894a7c0,412,456),(0x894a7f0,412,456),(0x894a898,375,374),(0x894a92c,375,374),(0x894a9a8,229,273),(0x894aab4,229,273)]:
   imm(a,old,new,'Sort characters: numeric column + scrollbar, width 273')
  for reason,ls in [
   ('Music shop controls',[(0x8920ef0,399,301),(0x8920efc,62,160),*( (a,407,309) for a in [0x8920f24,0x8920f5c,0x8920f94])]),
   ('Battle orientation help',[(0x88b3484,371,301),(0x88b3490,90,160),(0x88b34bc,379,309)]),
   ('Assembly vote title',[(0x89376e4,127,80),(0x89376ec,127,80),(0x89376f8,226,320),(0x8937720,135,88)]),
   ('Battle receipt tiles',[(0x88b4bcc,340,253),(0x88b4bd8,121,208),(0x88b4c34,348,261)]),
   ('Item world court portal',[(0x88bf7f8,295,245),(0x88bf804,166,216),(0x88bf82c,303,253)])]:
   for a,old,new in ls:imm(a,old,new,reason)
  patch(EB,bytes(e))
  length=struct.unpack_from('<I',iso,SD)[0];packed=iso[SO:SO+length];raw=dec(packed);members=list(start(raw));buf=bytearray(raw);pos=16+32*len(members)
  edited=[]
  changes={93:b'Jefes derrotados',94:b'\xf0TGeneral de obj. vencido!',95:b'\xf0TRey de obj. vencido!',96:b'\xf0TDios de obj. vencido!',551:b'\x81\xa0Ver objetos',635:b'Volver a la base',636:b'Votar a favor',637:b'Votar en contra',673:b'Elige un objeto para sobornar en nombre del proponente',690:b'Influencia: %3d puntos',910:b'Sin acusaciones',1091:b'Antecedentes penales'}
  for k,b in members:
   if k=='InProgramTxtDB.dat':
    old=parse(b);new=old.copy()
    for i,v in changes.items():new[i]=v;edited.append(dict(id=i,old=old[i].hex(),new=v.hex()))
    bb=(b[:8]+b'\0\0'.join(new)+b'\0\0').ljust(len(b),b'\0');assert len(bb)==len(b) and parse(bb)==new
    buf[pos:pos+len(b)]=bb
   pos+=len(b)
  target=bytes(buf);z=lzs_replay(packed,target);(P/'start_target.bin').write_bytes(target);(P/'start_replay.bin').write_bytes(z)
  if len(z)>length:
   subprocess.run([str(P/'exact_lzs'),str(P/'start_target.bin'),str(P/'start_replay.bin'),str(P/'start_exact.bin'),str(length)],check=True);z=(P/'start_exact.bin').read_bytes()
  elif len(z)<length:z=pad(z,length)
  assert len(z)==length and dec(z)==target
  after=list(start(dec(z)));assert [k for (k,a),(l,b) in zip(members,after) if a!=b]==['InProgramTxtDB.dat']
  patch(SO,z)
  pmf=(P/'MOV00_uniform.pmf').read_bytes();assert len(pmf)==ML and sha(pmf)=='0ef9e5773d5a102cee7753216af654de7b88f22798b083940d0243832b050b93'
  patch(MO,pmf)
  (P/'patches.json').write_text(json.dumps(patches));(P/'edits.json').write_text(json.dumps(dict(mips=insts,db=edited,pmf=sha(pmf)),indent=2))
if __name__=='__main__':main()
