from pathlib import Path
import hashlib,json,struct,gzip,base64,subprocess,sys,tempfile
P=Path(__file__).resolve().parent; A=P/'assets'
H=lambda b:hashlib.sha256(b).hexdigest()
u=lambda b,p=0:struct.unpack_from('<I',b,p)[0]
def verify(b,h,label=''):
 assert H(b)==h,(label,H(b),h)
def readjson(n):
 p=A/n;return json.loads(gzip.decompress(p.read_bytes()) if n.endswith('.gz') else p.read_bytes())
def choose(rows,i,last='last'):return next(r for r in rows if r['first']<=i<r[last])
def delta(b,p):
 verify(b,p['source_sha256'],'source');assert len(b)==p['source_bytes']
 d=gzip.decompress((A/p['delta']).read_bytes());assert d[:6]==b'D2DP1\0';o=bytearray();k=6
 while d[k]:
  op=d[k];k+=1
  if op==1:
   off=struct.unpack_from('<Q',d,k)[0];k+=8;n=u(d,k);k+=4;assert off+n<=len(b);o+=b[off:off+n]
  elif op==2:
   n=u(d,k);k+=4;o+=d[k:k+n];k+=n
  else:raise ValueError(op)
 assert k+1==len(d) and len(o)==p['target_bytes'];verify(o,p['target_sha256'],'delta target');return bytes(o)
def dec(s):
 assert s[:4]==b'dat\0' and u(s,8)==len(s)-4
 size=u(s,4);m=s[12];o=bytearray();i=16
 while i<len(s):
  x=s[i];i+=1
  if x!=m:o.append(x);continue
  dd=s[i];i+=1
  if dd==m:o.append(m);continue
  n=s[i];i+=1
  if dd>m:dd-=1
  assert 0<dd<=len(o) and n>0
  o.extend((o[-dd:]*((n+dd-1)//dd))[:n])
 assert len(o)==size;return bytes(o)
def compress(raw,s):
 with tempfile.TemporaryDirectory(dir=P) as d:
  a,h,o=[Path(d)/x for x in ('raw','header','out')]
  a.write_bytes(raw);h.write_bytes(s[:16]);subprocess.run([str(P/'lzs'),str(a),str(h),str(o)],check=True);out=o.read_bytes()
 # compressed byte size/header validated; full roundtrip once at final stage
 assert u(out,4)==len(raw) and u(out,8)==len(out)-4
 return out
def members(raw):
 n=u(raw);base=16+32*n;p=base;out={}
 for i in range(n):
  k=16+32*i;e=base+u(raw,k);name=raw[k+4:k+32].split(b'\0')[0].decode();assert p<=e<=len(raw) and name not in out;out[name]=raw[p:e];p=e
 assert p==len(raw);return out
def rebuild(raw,ch):
 ms=members(raw);assert ch.keys()<=ms.keys();base=16+32*len(ms);out=bytearray(raw[:base])
 for i,(n,b) in enumerate(ms.items()):
  out.extend(ch.get(n,b));struct.pack_into('<I',out,16+32*i,len(out)-base)
 return bytes(out)
def nis(b):
 assert b[:8]==b'NISPACK\0';d={}
 for i in range(u(b,12)):
  p=16+44*i;n=b[p:p+32].split(b'\0')[0].decode();off,size=struct.unpack_from('<II',b,p+32);assert off+size<=len(b);d[n]=(p,off,size)
 return d
def getstart(b):p,o,n=nis(b)['start_jp.lzs'];assert o+n==len(b);return b[o:o+n]
def putstart(b,s):
 p,o,n=nis(b)['start_jp.lzs'];assert o+n==len(b);z=bytearray(b[:o])+s;struct.pack_into('<I',z,p+36,len(s));return bytes(z)
def res(b,p):
 verify(b,p['before']);o=bytearray(b)
 if p.get('replacement'):o=gzip.decompress(base64.b64decode(p['replacement']))
 else:
  for offset,a,z in p['ranges']:
   a,z=bytes.fromhex(a),bytes.fromhex(z);assert len(a)==len(z) and o[offset:offset+len(a)]==a;o[offset:offset+len(a)]=z
 verify(o,p['after']);return bytes(o)
def archive(s,p):
 verify(s,p['before']);raw=dec(s);ms=members(raw);o=compress(rebuild(raw,{n:res(ms[n],v) for n,v in p['members'].items()}),s);assert len(o)==p['size'];verify(o,p['after']);return o
def db(b,labels,pre,post):
 verify(b,pre);vals=[v for v in b[8:].split(b'\0') if v];assert len(vals)==1105
 for i,a,z in labels:
  assert vals[i]==bytes.fromhex(a);vals[i]=bytes.fromhex(z)
 o=b[:8]+b''.join(v+b'\0\0' for v in vals);o+=b'\0'*(-len(o)%16);verify(o,post);return o
def role(b,p,v):
 verify(b,v['char_before']);assert len(b)==8+246*500;roles={bytes.fromhex(a):bytes.fromhex(z) for a,z in p['roles']};o=bytearray(b)
 for i in range(500):
  off=8+246*i+23;k=b[off:off+23].split(b'\0')[0]
  if k in roles:
   x=roles[k];assert len(x)<=19;o[off:off+23]=x.ljust(23,b'\0')
 verify(o,v['char_after']);return bytes(o)
def old_patch(b,i):
 m=readjson('manifest.json')
 for key in ['dlc','font_dlc']:b=delta(b,choose(m[key],i,'last_exclusive'))
 for n in ['system13_plan.json.gz','bank14_plan.json.gz']:
  v=choose(readjson(n)['dlc'],i);verify(b,v['input_edat']);b=putstart(b,archive(getstart(b),v['start']));verify(b,v['output_edat'])
 p=readjson('layout16_plan.json');v=choose(p['dlc'],i);verify(b,v['before']);s=getstart(b);verify(s,v['start_before']);raw=dec(s);ms=members(raw)
 s=compress(rebuild(raw,{'InProgramTxtDB.dat':db(ms['InProgramTxtDB.dat'],p['labels'],p['db']['before'],p['db']['after']),'char.dat':role(ms['char.dat'],p,v)}),s);verify(s,v['start_after']);assert len(s)==v['start_size'];b=putstart(b,s);verify(b,v['after'])
 c=readjson('compact21_plan.json');v=choose(c['dlc'],i);verify(b,v['before']);s=getstart(b);verify(s,v['start_before']);raw=dec(s);ms=members(raw)
 s=compress(rebuild(raw,{'InProgramTxtDB.dat':db(ms['InProgramTxtDB.dat'],[[r['id'],r['before'],r['after']] for r in c['labels']],c['db_before'],c['db_after'])}),s);verify(s,v['start_after']);assert len(s)==v['start_size'];b=putstart(b,s);verify(b,v['after']);return b
if __name__=='__main__':
 src=Path(sys.argv[1]);dst=Path(sys.argv[2]);dst.mkdir(exist_ok=True)
 for i in (0,5,9,13,17):
  n=f'DL_JP_{i:02d}.EDAT';b=(src/n).read_bytes();o=old_patch(b,i);(dst/n).write_bytes(o);print(n,len(o),H(o),flush=True)
