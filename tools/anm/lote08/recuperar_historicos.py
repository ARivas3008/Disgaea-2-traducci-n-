#!/usr/bin/env python3
"""Recover the five original V91-P02 audit tables exactly, without overwriting changed files."""
import argparse,hashlib,tempfile
from pathlib import Path
from auditar_iso import main as audit
EXPECTED={
 'ISO_FILES.tsv':'0eb0b787fb64b66ffbffdc92391ea26bec0f7def',
 'MAPAS.tsv':'1a1a634fad2e5961b9b327443b7dab553cf3097f',
 'MAPAS_COMPONENTES.tsv':'94ddc932f464e7368b3b129fcb9220aba5821b95',
 'NISPACK.tsv':'3707957268b17d9cebff0f5ab850488579814f3e',
 'TXP_QA.tsv':'a25507a6db683c37a627e9c36021df05a47d5b1b',
}
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def main(iso,repo):
 dest=repo/'audits/recuperacion'
 with tempfile.TemporaryDirectory() as t:
  src=Path(t);audit(iso,src)
  data={n:(src/n).read_bytes() for n in EXPECTED}
  for n,b in data.items():
   if blob(b)!=EXPECTED[n]:raise ValueError('Historical hash mismatch: '+n)
   if (dest/n).exists() and (dest/n).read_bytes()!=b:raise ValueError('Existing different file: '+n)
  dest.mkdir(parents=True,exist_ok=True)
  for n,b in data.items():
   if not (dest/n).exists():
    with (dest/n).open('xb') as f:f.write(b)
   print(n,blob((dest/n).read_bytes()))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('iso',type=Path);p.add_argument('repo',type=Path);a=p.parse_args();main(a.iso,a.repo)
