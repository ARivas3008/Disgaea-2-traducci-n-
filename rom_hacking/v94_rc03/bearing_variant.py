#!/usr/bin/env python3
"""Reproduce the three F0-only bearing variants tested in session 04.
Input: exact FontB resources after V91 glyphs and RC03 aliases.
Output: new developer resources, no ISO, no shared glyph edits."""
import argparse, hashlib, pathlib, struct, json
import numpy as np
BASE={
 "fontB.fnt":"b98b91a0fb65362021ec3ac3b1253e3888b00d63d519c8532baa07261be01c94",
 "fontB.ftd":"0de9cf63018eaadcc0556fe986e02d50f3145aa23bcaf20f8c2c1334c203687b",
 "FontB0000.txp":"ac47b974c353b9125d14051fe02f57f0a4ed5aa36e1cf2de310349bd05fea150",
 "FontB0001.txp":"ea0335db895ae6f0e6a3860846ecc3a7dcb96cd69c46f4485336fb1a83cbe9b1"}
TARGET={
 "fontB.fnt":"e492fcfb487d7e4f8a3782b19490c4fac23fe03a16356978dc7a253baee3ff2d",
 "fontB.ftd":"8822b7310cad20378570c5f8f504b35c1b882c1ff2d4e92a77620cd7b7285097",
 "FontB0001.txp":"f0177e7d2d42375e1752b38ceaa0134910d3d5486234a5b732355829f7ff296b"}
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def atlas(b):
 plane=np.frombuffer(b[1040:],np.uint8).reshape(64,16,8,16).transpose(0,2,1,3).reshape(512,256)
 a=np.empty((512,512),np.uint8);a[:,::2]=plane&15;a[:,1::2]=plane>>4
 return a
def cell(a,g):
 r,c=divmod(g%1296,36);return a[r*14:r*14+14,c*14:c*14+14]
def apply(resources):
 need(all(sha(resources[n])==h for n,h in BASE.items()),"Input hash mismatch")
 fnt=bytearray(resources["fontB.fnt"]);ftd=bytearray(resources["fontB.ftd"])
 a=atlas(resources["FontB0000.txp"]);b=atlas(resources["FontB0001.txp"])
 used=set(struct.unpack("<"+"H"*(len(fnt)//2),fnt))
 for trail,old,new,metric in [(0x71,64,2532,0x0902),(0x6e,61,2533,0x0a02),(0x89,32,2534,0x0902)]:
  pos=2*(0x2360+trail);src=cell(a,old);dst=cell(b,new)
  need(struct.unpack_from("<H",fnt,pos)[0]==old and struct.unpack_from("<H",ftd,pos)[0]==metric,"Alias mismatch")
  need(new not in used and not dst.any() and not src[:,:2].any() and src[:,2].any(),"Invalid target or bearing")
  dst[:,:12]=src[:,2:];need(np.array_equal(dst[:,:12],src[:,2:]) and not dst[:,12:].any(),"Ink altered")
  struct.pack_into("<H",fnt,pos,new);struct.pack_into("<H",ftd,pos,((metric>>8)+2)<<8)
 plane=b[:,::2]|(b[:,1::2]<<4)
 txp=resources["FontB0001.txp"][:1040]+plane.reshape(64,8,16,16).transpose(0,2,1,3).tobytes()
 out={"fontB.fnt":bytes(fnt),"fontB.ftd":bytes(ftd),"FontB0001.txp":txp}
 need(all(sha(out[n])==h for n,h in TARGET.items()),"Target hash mismatch")
 return out
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("source",type=pathlib.Path);p.add_argument("output",type=pathlib.Path);a=p.parse_args()
 r=apply({n:(a.source/n).read_bytes() for n in BASE})
 a.output.mkdir()
 for n,b in r.items():(a.output/n).write_bytes(b)
 print(json.dumps(TARGET,indent=2))
if __name__=="__main__":main()
