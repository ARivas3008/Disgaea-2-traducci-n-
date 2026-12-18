"""Extract input PMFs from an authenticated original JP ISO."""
import sys,json,hashlib,mmap
from pathlib import Path
P=Path(__file__).resolve().parent
with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
 assert hashlib.sha256(m).hexdigest()=='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
 (P/'pmf').mkdir(exist_ok=True)
 for path,(o,n,_) in json.loads((P/'inventory.json').read_text())['jp'].items():
  if path.endswith('.PMF'):(P/'pmf'/Path(path).name).write_bytes(m[o:o+n])
