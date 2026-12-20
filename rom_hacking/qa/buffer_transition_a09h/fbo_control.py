import sys,time
from pathlib import Path
d=Path(sys.argv[1]);start=time.monotonic()
def frame():
 try:return int((d/'gl.tsv').read_text().splitlines()[-1].split()[0])
 except Exception:return 0
while time.monotonic()-start<120:
 try:fr=[int(l.split()[0]) for l in (d/'io.tsv').read_text().splitlines() if 375390208<=int(l.split()[2])<391161856]
 except Exception:fr=[]
 if fr and frame()>=fr[0]+65:break
 time.sleep(.08)
else:raise RuntimeError('first PMF not reached')
f=frame();(d/'frames'/'key').write_text('40 100')
print('start sent at',f,flush=True)
while frame()<f+180 and time.monotonic()-start<160:time.sleep(.15)
print('done',frame(),flush=True)
