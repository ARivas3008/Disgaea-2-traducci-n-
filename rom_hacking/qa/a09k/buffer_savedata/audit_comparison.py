#!/usr/bin/env python3
"""Compare native PSP 480x272 presented RGB and 2MiB PSP VRAM dumps."""
import numpy as np,json,hashlib
from PIL import Image
from pathlib import Path
def load(p):return np.asarray(Image.open(p).convert('RGB'))[:,:480,:]
def sha(b):return hashlib.sha256(b).hexdigest()
def screen(paths):
 a,b=map(load,paths);diff=np.any(a!=b,2);ys,xs=np.where(diff)
 return dict(pixels=480*272,identical=int(np.count_nonzero(~diff)),different=int(diff.sum()),difference_bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if xs.size else None,background_at_10_50=[a[50,10].tolist(),b[50,10].tolist()],rgb_sha256=[sha(a.tobytes()),sha(b.tobytes())])
def vram(paths):
 a,b=[np.fromfile(x,dtype=np.uint8) for x in paths];d=a!=b;assert len(a)==len(b)==0x200000
 return dict(bytes=len(a),identical=int((~d).sum()),different=int(d.sum()),sha256=[sha(a),sha(b)],ranges=[dict(start=hex(0x04000000+i),end=hex(0x04000000+i+0x20000-1),different=int(d[i:i+0x20000].sum()),nonzero_JP=int(np.count_nonzero(a[i:i+0x20000])),nonzero_A09K=int(np.count_nonzero(b[i:i+0x20000]))) for i in range(0,len(d),0x20000)])
tags=('JP','K')
result=dict(emulator="PPSSPP 1.20.4 OpenGL 1x, FrameSkip 0, PostShader Off",comparison="JP versus A09K; clean boot, empty savedata",check=dict(screen=screen([Path('boot')/t/'frames/frame_000075.ppm' for t in tags]),vram=vram([Path('boot')/t/'check_vram.bin' for t in tags]),cpu=[json.loads((Path('boot')/t/'check.json').read_text()) for t in tags]),fade={str(n):screen([Path(t)/'frames'/f'frame_{n:06}.ppm' for t in tags]) for n in [50,75,100,125,150]},load=dict(screen=screen([Path(t)/'frames/stableload.ppm' for t in tags]),vram=vram([Path(t)/'stable_buffers_memory_read_base64.bin' for t in tags]),cpu=[json.loads((Path(t)/'stable_buffers.json').read_text())[0] for t in tags]),renderColor_available=False,notes="GPU renderColor download failed in both; presented RGB captured with glReadPixels before SDL swap, raw PSP VRAM read via debugger. 481st host pixel excluded from 480x272 native area. User's populated save not available, so utility tested without save data. Different raw VRAM ranges cannot be attributed to exact resources without GE trace; raw VRAM is not host FBO. No ISO modification.")
assert result['check']['screen']['difference_bbox'] and result['load']['screen']['different']==0
Path('QA_SAVEDATA_BUFFERS.json').write_text(json.dumps(result,indent=2))
print('check',result['check']['screen'],'load',result['load']['screen'])
