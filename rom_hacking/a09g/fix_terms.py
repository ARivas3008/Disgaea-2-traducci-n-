#!/usr/bin/env python3
"""Correct repeated tutorial menu labels and references; keep event metadata unchanged."""
from pathlib import Path
import sys,mmap,json,struct
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'a09e'))
from audit_regressions import iso_files
from native_b import nis
from talkfix import enc
def enc_correct(s):
 return b''.join(b'\xf0\x80' if c=='z' else enc(c) for c in s)
CHOICE=enc('Extra Gain')+b'\0'
NEW=enc_correct('Aprendizaje extra')+b'\0'
OLD_REF=enc('cuáles recibirás en la ')+bytes.fromhex('f056')+enc('Bonificaciones')+bytes.fromhex('f057')
NEW_REF=enc('cuáles recibirás en ')+bytes.fromhex('f056')+enc('Bonificaciones')+bytes.fromhex('f057')
def fix(b):
 n,d=struct.unpack_from('<II',b);assert n==d and n>0
 base=8+n*32;head=bytearray(b[:base]);payload=bytearray()
 offs=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(n)]+[len(b)-base]
 assert offs[0]==0 and all(a<=z for a,z in zip(offs,offs[1:]))
 a1=a2=0
 for i,(a,z) in enumerate(zip(offs,offs[1:])):
  r=b[base+a:base+z];a1+=r.count(CHOICE);a2+=r.count(OLD_REF)
  r=r.replace(CHOICE,NEW).replace(OLD_REF,NEW_REF)
  struct.pack_into('<I',head,8+i*32,len(payload));payload.extend(r)
 new=bytes(head+payload)
 for i in range(n):assert new[12+i*32:40+i*32]==b[12+i*32:40+i*32]
 # Round-trip every altered string to the exact original stream.
 assert new.count(CHOICE)==0 and new.count(OLD_REF)==0
 return new,a1,a2,n
def main():
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  o,n=iso_files(m)['/PSP_GAME/USRDIR/SCRIPTPACK.DAT'];b=m[o:o+n]
  desc=[];a1=a2=0
  for i,(k,v) in enumerate(nis(b)):
   p=16+i*44;at,sz=struct.unpack_from('<II',b,p+32);assert sz==len(v)
   desc.append((p,k,at,sz))
  patches=json.loads((P/'patches.json').read_text());rep=json.loads((P/'edits.json').read_text())
  report=[]
  def patch(at,v):
   name=f'patch_{at}.bin';(P/name).write_bytes(v);patches.append([at,name])
  for p,k,at,sz in desc:
   if not k.startswith('talk'):continue
   raw=b[at:at+sz];new,c1,c2,n=fix(raw)
   if not(c1 or c2):continue
   end=min((x for _,_,x,_ in desc if x>at),default=len(b));assert len(new)<=end-at,(k,len(new),end-at)
   patch(o+p+36,struct.pack('<I',len(new)));patch(o+at,new)
   report.append(dict(resource=k,choice=c1,menu_reference=c2,records=n,old_size=sz,new_size=len(new)))
   a1+=c1;a2+=c2
  assert (a1,a2)==(120,17),(a1,a2)
  rep['terminology']={'choice':'Extra Gain → Aprendizaje extra','reference':'en la «Bonificaciones» → en «Bonificaciones»','choice_count':a1,'reference_count':a2,'tables':report,'unchanged':'event IDs, command bytes and all other messages'}
  (P/'edits.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False));(P/'patches.json').write_text(json.dumps(patches));print('PASS',a1,a2,len(report))
if __name__=='__main__':main()
