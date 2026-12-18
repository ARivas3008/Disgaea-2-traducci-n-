"""Match PPSSPP framebuffer snapshots to decoded 4-Hz reference frames, without shipping original graphics."""
import sys,pathlib,json,subprocess
import numpy as np
from PIL import Image
P=pathlib.Path(__file__).resolve().parent
src=pathlib.Path(sys.argv[1]);folder=pathlib.Path(sys.argv[2])
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-map','0:v','-vf','fps=4,scale=64:36:flags=area,format=gray','-an','-f','rawvideo','-'])
ref=np.frombuffer(raw,np.uint8).reshape(-1,36,64).astype(np.float32)
records=[]
for f in sorted(folder.glob('*.ppm')):
 try:
  im=Image.open(f).convert('L').resize((64,36),Image.Resampling.BOX);a=np.array(im,np.float32)
 except Exception:continue
 d=((ref-a)**2).mean((1,2));idx=int(d.argmin());records.append(dict(file=f.name,reference_seconds=idx/4,rmse=round(float(d[idx]**.5),2)))
(P/'frame_matches.json').write_text(json.dumps(records,indent=2))
for r in records:
 if r['rmse']<14 and (r['reference_seconds']>30 and (int(r['reference_seconds'])%5==0 or r['reference_seconds']>100)):print(r)
