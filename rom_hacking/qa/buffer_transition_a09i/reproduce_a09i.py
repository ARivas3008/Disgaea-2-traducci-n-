#!/usr/bin/env python3
"""Reproduce using privately obtained JP ISO and the cumulative A09H delta.
Place build_a09i.py, build_cumulative.py and vcdiff.py alongside this file.
Use a private working folder; reconstruction does not publish ROM or save states.
"""
from pathlib import Path
import sys,mmap,hashlib,json,subprocess
from vcdiff import spans
P=Path(__file__).resolve().parent
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
H='3dce3b5841fdcdd56db9d39ac90378cbb615bbfe232b650e4a28fcb2489bc0c6'
DH='4ab31709a6d106c7e5a1508d11026f1864b6402043959dd6f2639c82b7e9c233'
BASE=859052032
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 jp,delta=map(lambda x:Path(x).resolve(),sys.argv[1:3])
 d=delta.read_bytes();assert sha(d)==DH
 with jp.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as j,(P/'A09H.iso').open('wb') as out:
  assert sha(j)==JP
  for q,k,dp,sr in spans(d):
   assert q==out.tell();out.write(d[dp:dp+k] if dp is not None else j[sr:sr+k])
 with (P/'A09H.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as h:
  assert sha(h)==H;(P/'eboot_h.elf').write_bytes(h[BASE:BASE+3745216])
 subprocess.run([sys.executable,str(P/'build_a09i.py')],check=True)
 h=(P/'eboot_h.elf').read_bytes();i=(P/'eboot_i.elf').read_bytes()
 ranges=[(44,46),(0x8835504-0x8803fac,0x8835504-0x8803fac+8),(0x38cc00,0x38cca0+776)]
 assert all(h[a:b]==i[a:b] for a,b in [(0,44),(46,ranges[1][0]),(ranges[1][1],ranges[2][0]),(ranges[2][1],len(h))])
 edits=[]
 for k,(a,b) in enumerate(ranges):
  name=f'edit_{k}.bin';(P/name).write_bytes(i[a:b]);edits.append([BASE+a,name])
 (P/'patches.json').write_text(json.dumps(edits))
 (P/'edits.json').write_text(json.dumps({'purpose':'Depth guard for strict final alpha-254 untextured 480x272 black quad; save previous depth and restore','hook':'0x08835504','code':'0x08d40800','rom_base':'A09H','dlc_update_required':False}))
 dest=P/'Disgaea2_RC13D_P21_A09I_FULL_ISO_Experimental.xdelta'
 subprocess.run([sys.executable,str(P/'build_cumulative.py'),str(delta),str(jp),str(P/'A09H.iso'),str(dest),str(P/'A09I_decoded.iso')],check=True)
 assert sha(dest.read_bytes())=='8971ec0c4a0ab829f32cfa88f680ad68869cdbdfdb0a2e98c4e4ee7d59cadf77'
if __name__=='__main__':main()
