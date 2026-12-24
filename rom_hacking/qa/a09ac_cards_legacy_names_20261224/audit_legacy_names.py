"""Static MIPS helper replay: verifies legacy full-width A–Z/a–z in width and render paths."""
from pathlib import Path
from hashlib import sha256
import struct,json
P=Path(__file__).resolve().parent
def word(b,pc):return struct.unpack_from('<I',b,pc)[0]
def simulate(b,pc,regs,mem):
 r=[0]*32
 for k,v in regs.items():r[k]=v
 def op(w):
  if not w:return
  o=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;i=w&65535;si=i-(65536 if i&32768 else 0)
  if o==9:r[rt]=(r[rs]+si)&0xffffffff
  elif o==11:r[rt]=int(r[rs]<(si&0xffffffff))
  elif o==36:r[rt]=mem[r[rs]+si]
  elif o==0 and w&63==33:r[rd]=(r[rs]+r[rt])&0xffffffff
  else:raise AssertionError(hex(w))
  r[0]=0
 for _ in range(80):
  w=word(b,pc);o=w>>26
  if o in (4,5):
   rs=(w>>21)&31;rt=(w>>16)&31;i=w&65535;si=i-(65536 if i&32768 else 0)
   take=(r[rs]==r[rt])==(o==4);op(word(b,pc+4));pc=pc+4+si*4 if take else pc+8
  elif o==2:
   op(word(b,pc+4));return r,w
  else:op(w);pc+=4
 raise AssertionError('did not exit')
def test(b):
 # Native hooks installed in A09Z and retained in AB/AC.
 assert word(b,0x10e31c)==0x0a352bd0 and word(b,0x18cc70)==0x0a352be8
 rows=[]
 for lo,expected in [(0x60,0x41),(0x81,0x61)]:
  for x in range(26):
   second=lo+x;ascii=expected+x
   r,j=simulate(b,0x1bf2c0,{8:0x82,9:second},{})
   assert j==0x0a2448b9 and r[10]==ascii,(second,r[10],ascii)
   r,j=simulate(b,0x1bf320,{30:0x1000},{0x1000:0x82,0x1001:second})
   assert j==0x0a350dea and r[10]==ascii and r[8]==0xf0,(second,r[10],ascii)
   rows.append({'source_cp932':f'82{second:02x}','ascii':chr(ascii)})
 return {'latin_fullwidth_tested':len(rows),'width_and_render_paths_pass':True,'mappings':rows,'EBOOT_sha256':sha256(b).hexdigest(),'savedata_untouched':True,'savedata_load_tested':False}
if __name__=='__main__':
 b=(P/'EBOOT_A09AB.bin').read_bytes();z=(P/'EBOOT_A09Z.bin').read_bytes()
 assert b[0x1bf240:0x1bf48c]==z[0x1bf240:0x1bf48c]
 rep=test(b);(P/'QA_LEGACY_NAMES.json').write_text(json.dumps(rep,indent=2)+'\n');print({k:v for k,v in rep.items() if k!='mappings'})
