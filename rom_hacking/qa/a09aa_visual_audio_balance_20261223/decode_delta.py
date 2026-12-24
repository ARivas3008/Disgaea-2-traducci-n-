from vcdiff import spans
from pathlib import Path
import mmap,sys,hashlib
src,patch,out=map(Path,sys.argv[1:]);h=hashlib.sha256()
with src.open('rb') as sf,patch.open('rb') as pf,out.open('wb') as w,mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(pf.fileno(),0,access=mmap.ACCESS_READ) as d:
 for q,n,dp,sp in spans(d):
  x=d[dp:dp+n] if sp is None else s[sp:sp+n];assert len(x)==n;w.write(x);h.update(x)
print(out,h.hexdigest(),out.stat().st_size)


