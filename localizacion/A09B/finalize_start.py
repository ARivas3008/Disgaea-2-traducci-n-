from pathlib import Path
import json,subprocess
from native_b import dec,start,lzs_replay
p=Path(__file__).resolve().parent
a=(p/'start_before.bin').read_bytes();b=(p/'start_target.bin').read_bytes()
z=lzs_replay(a,b);(p/'start_replay.bin').write_bytes(z)
subprocess.run([str(p/'exact_lzs'),str(p/'start_target.bin'),str(p/'start_replay.bin'),str(p/'patch_511639552.bin'),str(len(a))],check=True)
c=(p/'patch_511639552.bin').read_bytes();assert len(a)==len(c) and dec(c)==b
x=list(start(dec(a)));y=list(start(dec(c)));assert {k for (k,v),(l,w) in zip(x,y) if v!=w}=={'anm0000.dat','WISH2.dat'}
q=json.loads((p/'patches.json').read_text())
q=[v for v in q if v[0]!=511639552]+[[511639552,'patch_511639552.bin']]
(p/'patches.json').write_text(json.dumps(q))
