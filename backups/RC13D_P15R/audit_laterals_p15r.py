#!/usr/bin/env python3
"""Reproduce the P15Q fixed-origin audit. No game data is exported."""
import argparse, collections, hashlib, json, pathlib, struct
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("iso",type=pathlib.Path);a=p.parse_args()
 with a.iso.open("rb") as f:
  assert hashlib.file_digest(f,"sha256").hexdigest()=="1cdb5ca061443db0c90dcde0ade126f6a6eb888a9df9aeacd2cddcc1482ffc3d"
  f.seek(859052032);b=f.read(3713152)
 assert hashlib.sha256(b).hexdigest()=="df6e3694d7ae603b4502b74cc449dad74ac9dda8969a77966b05c1ca505bb489"
 def u(v):return struct.unpack_from("<I",b,v-0x08803fac)[0]
 calls=[v for v in range(0x08804000,0x08964a98,4) if u(v)==0x0e23c5e2]
 assert len(calls)==96
 rows=[]
 for a in calls:
  vals={}
  for v in range(a-68,a+8,4):
   w=u(v)
   if w>>26 in (9,13) and (w>>21)&31==0 and (w>>16)&31 in (4,5,6,7,8,9):
    n=w&65535;vals[(w>>16)&31]=(n-65536 if w>>26==9 and n&32768 else n,v)
  if vals.get(4,(None,))[0] not in (100,380):continue
  x,y=vals[4],vals[5]
  vs=[(v,u(v)) for v in range(a-56,a+8,4)]
  rows.append(dict(call=f"0x{a:08x}",x=x[0],y=y[0],x_instruction=f"0x{x[1]:08x}",y_instruction=f"0x{y[1]:08x}",item_pointer_load=[f"0x{v:08x}:{w&65535:04x}" for v,w in vs if w>>26==35 and ((w>>16)&31)==11],message_pointer_add=[f"0x{v:08x}:{w&65535:04x}" for v,w in vs if w>>26==9 and ((w>>16)&31)==10 and ((w>>21)&31)==10]))
 assert len(rows)==52
 assert u(0x088f1828)==0xa6150030 and u(0x088f1ad0)==0xa6110034
 print(json.dumps(rows,indent=2))
if __name__=="__main__":main()
