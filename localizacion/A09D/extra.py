from native_b import *
import json,hashlib
from pathlib import Path
P=Path(__file__).parent
H=lambda b:hashlib.sha256(b).hexdigest()
def build_extra(pack,startbuf,members,visual):
 """Apply exact original duplicate candidates manually verified in contact sheet.
 The source and destination palette bank 0 and all UV are identical. For presenter
 colour variants only, each destination's remaining palette banks stay unchanged.
 """
 an=dict(nis(pack));groups=json.loads((P/'duplicate_audit_before.json').read_text())['candidates']
 startchunks=dict(members); modified={};ext=[]
 def get(key):
  container,name,bi,ti=key.split('/');s=modified.get((container,name))
  if s is None:s=startchunks[name] if container=='START' else (dec(an[name]) if name.endswith('.lzs') else an[name])
  return (container,name),s,atlas(s,int(bi),int(ti))
 for g in groups:
  _,src,a=get(g['translated'][0])
  for dstkey in g['unchanged']:
   k,dst,b=get(dstkey)
   assert (a['w'],a['h'],a['nb'],a['uv'])==(b['w'],b['h'],b['nb'],b['uv'])
   n=4*(1<<a['nb']);p0=src[a['paloffs'][0]:a['paloffs'][0]+n]
   assert p0==dst[b['paloffs'][0]:b['paloffs'][0]+n]
   assert len(a['paloffs'])==len(b['paloffs'])
   equal=all(src[o:o+n]==dst[q:q+n] for o,q in zip(a['paloffs'],b['paloffs']))
   if not equal:assert g['translated'][0]=='ANM/anm8709.dat/6/1'
   assert a['raw']!=b['raw']
   # Only pixel indices; native animation, CLUT and UV remain immutable.
   v=b['o'];modified[k]=dst[:v]+a['raw']+dst[v+len(a['raw']):]
   assert len(modified[k])==len(dst)
   visual.append(dict(asset=dstkey,source=g['translated'][0],before=H(b['raw']),after=H(a['raw']),dimensions=[a['w'],a['h']],uv_count=len(a['uv']),palette_unchanged=True,all_source_palettes_equal=equal))
 for (c,k),b in modified.items():
  if c=='START':startchunks[k]=b
  else:
   assert not k.endswith('.lzs')
   for i in range(struct.unpack_from('<I',pack,12)[0]):
    p=16+44*i;name=pack[p:p+32].split(b'\0')[0].decode('ascii')
    if k==name:
     off,sz=struct.unpack_from('<II',pack,p+32);assert sz==len(b);ext.append((off,b));break
   else:raise AssertionError(k)
 buf=bytearray(startbuf);pos=16+32*len(members)
 for k,b in members:buf[pos:pos+len(b)]=startchunks[k];pos+=len(b)
 return bytes(buf),ext
