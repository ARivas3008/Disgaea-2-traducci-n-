from probe import *
codes={c:0x5c+i+(0x5c+i>=0x7f) for i,c in enumerate(string.printable[:95]) if 32<=ord(c)<=126};codes.update({c:0x40+i for i,c in enumerate('áéíóúÁÉÍÓÚñÑüÜäàìùāō')});codes.update({c:0x54+i for i,c in enumerate('¡¿«»º—·–')});inv={v:k for k,v in codes.items()}
def encode(t):return b''.join(bytes([0xf0,codes[x]]) for x in t)
def width(t,fnt,ftd):
 total=0
 for c in t:
  q=0x2360+codes[c];g=struct.unpack_from('<H',fnt,q*2)[0];w=15-(struct.unpack_from('<H',ftd,q*2)[0]>>8);assert g and 0<w<=15,(c,g,w);total+=w
 return total
ROW=re.compile(rb'\x01(?:\x7f\x1a[\x20-\x7e]{3}|[^\x00\x01-\x1f]+)\x00')
def main():
 with open(glob.glob('upload/*xdelta')[0],'rb') as f,open('a09q_work/source.iso','rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as d,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as s:
  v=Virtual(d,s);t=v.tree();read=lambda x:v.read(*t[x]);st=dict(start(dec(read('/PSP_GAME/USRDIR/START_JP.LZS'))));pk=dict(nis(read('/PSP_GAME/USRDIR/SCRIPTPACK.DAT')))
  for a,b in [('COUNTER','CONTRA'),('NEXT','SIG.'),('UNDERSTAND','ENTIENDES')]: print('width',a,width(a,st['fontB.fnt'],st['fontB.ftd']),b,width(b,st['fontB.fnt'],st['fontB.ftd']),flush=True)
  for name,blob in {**st,**pk}.items():
   if not(name.startswith('talk') and name.endswith('.dat')):continue
   for i,(ev,rb) in enumerate(recs(blob)):
    if ev in {2002723,2003723}:
     print(name,i,ev,'inline encoded counter',rb.count(encode('COUNTER')),'ascii',rb.count(b'COUNTER'),'bank ids',ids(rb),flush=True)
  z=zipfile.ZipFile(glob.glob('upload/*zip')[0]);seen=set()
  for name in z.namelist():
   b=z.read(name);h=hashlib.sha256(b).hexdigest()
   if h in seen:continue
   seen.add(h);ss=dict(start(dec(dict(nis(b))['start_jp.lzs'])));ev,rb=recs(ss['talk00.dat'])[1716]
   for m in ROW.finditer(rb):
    txt=''.join(inv.get(x,'?') for x in m[0][2:-1:2]) if m[0][1]==0xf0 else ''
    if 'right' in txt.lower() or 'Exactamente' in txt or 'That' in txt:
     print(name,'row english?', 'That' in txt,'exact word?', 'Exactamente' in txt,'bytes',len(m[0]),'encoded candidate',txt=="¡That's right! ¡Exactamente!",'rowhash',hashlib.sha256(m[0]).hexdigest(),flush=True)
if __name__=='__main__':main()

