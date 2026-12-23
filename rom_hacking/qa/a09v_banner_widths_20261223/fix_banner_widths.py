"""A09V: measure actual text when the shared banner width routine receives a bank marker.
Requires the privately reconstructed A09U ELF. No images or original game resources exported.
"""
import hashlib,struct,json
from pathlib import Path
from fit import width
SHA='06fdb3ab59a25b920b1749173a73b7d211a055675fd207dd6329a66dbbfb7297'
BASE=0x08804000;BIAS=BASE-0x54
SITE=0x089215b4;FALLBACK=0x089215e0;N=1683;BANK=0x18f000
TABLE_VA=0x08d497c0;TABLE_OFF=0x1bd8c0;CAP=464
sha=lambda x:hashlib.sha256(x).hexdigest()
def I(op,rs,rt,n):return op<<26|rs<<21|rt<<16|(n&65535)
def R(rs,rt,rd,s,f):return rs<<21|rt<<16|rd<<11|s<<6|f
def build(e):
 assert sha(e)==SHA and e[:4]==b'\x7fELF'
 ph=struct.unpack_from('<I',e,28)[0];cnt=struct.unpack_from('<H',e,44)[0]
 assert (ph,cnt)==(0x1bf000,7)
 headers=[struct.unpack_from('<8I',e,ph+32*i) for i in range(cnt)]
 last=headers[-1];assert last==(1,0x1bd100,0x8d49000,0,0x7c0,0x7c0,5,16)
 assert last[1]+last[4]==TABLE_OFF and last[2]+last[5]==TABLE_VA
 def off(a):
  for t,o,v,_,n,*_ in headers:
   if t==1 and v<=a<v+n:return o+a-v
  raise ValueError(hex(a))
 # The renderer checks a 24-entry resident exact-override table before reading bank bytes.
 overrides={}
 for i in range(24):
  p=off(0x8d44e1c)+i*116;pos=struct.unpack_from('<I',e,p)[0]
  k=(pos-BANK)//112;assert 0<=k<N and pos==BANK+112*k and k not in overrides
  overrides[k]=e[p+4:p+116].split(b'\0')[0]
 ws=[]
 for k in range(N):
  p=BANK+k*112;raw=overrides.get(k,e[p:p+112].split(b'\0')[0])
  assert b'~@' not in raw
  n=width(e,raw);assert 0<=n<1024
  ws.append(n)
 # Preserve the previous fallback for descriptions that cannot fit a single native screen.
 # All known proposal and skill titles fit this bound.
 table=struct.pack('<%dH'%N,*[w if w<=CAP else 0xffff for w in ws])
 assert TABLE_OFF+len(table)<ph and not any(e[TABLE_OFF:TABLE_OFF+len(table)])
 out=bytearray(e);out[TABLE_OFF:TABLE_OFF+len(table)]=table
 struct.pack_into('<II',out,ph+6*32+16,last[4]+len(table),last[5]+len(table))
 # Original prefix parsing validates exact marker syntax, and leaves decimal ID in t3.
 # The fallback remains at its original address. Replace table search only.
 a=off(SITE)
 old=struct.unpack_from('<11I',e,a);assert old[0]==I(15,0,9,0x088f) and old[1]==I(13,9,9,0x1874)
 # 11 instructions at 0x...15b4..15dc. Existing fallback and return untouched.
 def branch(op,rs,rt,pc,dst):return I(op,rs,rt,(dst-(pc+4))//4)
 # Fold comparison into the sentinel table: 0xffff only; use signed LH and BLTZ.
 words=[I(11,11,8,N),branch(4,8,0,SITE+4,FALLBACK),R(0,11,11,1,0),
  I(15,0,9,TABLE_VA>>16),I(13,9,9,TABLE_VA&65535),R(9,11,9,0,33),
  I(33,9,2,0),I(1,2,0,(FALLBACK-(SITE+28+4))//4),0,R(31,0,0,0,8),0]
 assert len(words)==11
 struct.pack_into('<11I',out,a,*words)
 assert len(out)==len(e) and out[off(FALLBACK):off(FALLBACK)+16]==e[off(FALLBACK):off(FALLBACK)+16]
 # other hook addresses, maps, title parser and original data unchanged
 report={'old_elf_sha256':sha(e),'new_elf_sha256':sha(out),'marker_rows':N,'max_width':max(ws),'over_screen_fallback':sum(w>CAP for w in ws),'resident_overrides':len(overrides),'old_marker_1091_fallback_width':120,'new_marker_1091_width':ws[1091],'table_va':hex(TABLE_VA),'table_bytes':len(table),'hook_site':hex(SITE),'unchanged_direct_text_fallback':True,'new_segment_count':cnt}
 return bytes(out),table,report,ws
if __name__=='__main__':
 e=Path('A09U.elf').read_bytes();o,t,r,w=build(e);Path('A09V.elf').write_bytes(o);Path('width_report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
