"""Report audio capture metrics; does not distribute original PCM."""
from pathlib import Path
import hashlib, json
import numpy as np
D=Path(__file__).parent/'runtime'
out=[]
for n in ('on','off'):
 p=D/n/'audio.raw';size=p.stat().st_size
 a=np.memmap(p,dtype='<i2',mode='r',shape=(size//2,));q=a[:len(a)//2048*2048].reshape(-1,2048);nz=(q!=0).any(1);eq=(q[1:]==q[:-1]).all(1)&nz[1:]&nz[:-1]
 out.append(dict(mode=n,fill_audio_gaps=n=='on',bytes=size,sha256=hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),blocks=len(q),nonzero_blocks=int(nz.sum()),adjacent_byte_identical_nonzero_blocks=int(eq.sum()),repeat_ratio=float(eq.sum()/max(1,nz.sum())),captured_frames=len(list((D/n/'frames').glob('*.ppm')))))
r={'emulator':'PPSSPP 1.20.4 Linux SDL/GLES 1x; disk audio output; 80s independent clean boot runs','iso_sha256':'6e9c1ddac7d7d2570a703b51eff6de84fb583d613a32a6e8ad7b2fc0478e7193','runs':out,'method':'S16 output in 4096-byte blocks, count immediately adjacent identical nonzero blocks. Not a test of superposed BGM tracks. Boot only; not a battle transition.','official_setting':'https://www.ppsspp.org/docs/settings/audio/','battle_audio_certified':False,'font_runtime_certified':False}
print(json.dumps(r,indent=2));(D.parent/'QA_AUDIO_AB.json').write_text(json.dumps(r,indent=2)+'\n')
