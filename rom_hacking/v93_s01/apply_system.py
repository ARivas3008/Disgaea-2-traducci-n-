#!/usr/bin/env python3
"""V93-S01: deterministic native system + FontB batch, from original JP inputs.
No ROM or proprietary original resources are distributed. Python 3, numpy, g++.
"""
import argparse, base64, hashlib, json, pathlib, re, shutil, struct, subprocess, tempfile, zlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
P=pathlib.Path
HERE=P(__file__).resolve().parent
ISO_SHA="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
PLAN_SHA="348657adcc53e1124037d2f96c7d107bdb99bbebe0283071b448e137bd004f6d"
START_SHA="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"
BASE_OUT="5550e5ddf5780a4d8a411df6d83b28f7dfc9d74f31dc762d63ace5b0480c99e7"
PBP_SHA="84f9786496dd920b45c68d8b09be96bfaa4886a768193ee38e6272319dbf60d6"
VARIANTS=[
(0,5,"1eefba5adb682ec0b4422884c06130441e466bda4b3630739f666dddb1a15f51","fe96431e2881a3a3166163be46fc3977a78731814e441d775e07d7c2f7ed3aed","9550e7b2b3c4afddc8786625f4155a3f042f617e030652910dbaff1f3538ef35","b2f96121c682a439abbce42c4453beb0266d750ce334671ebaf3cc737941737e"),
(5,9,"d74b94213784ff2b8bbf4732cba2eb99900d4b5dd3e1b86de2d1b1c813217bf8","3a43d79e4cc5d2db32f1282eb7c072a39bfd2f8c603b1f8b3a1fa7cd23b26c3d","a60d41cc9d94bd0c89a5656e37238752744c9afcc034199b83d8fd3bdd8350ed","5cfd43471bf7231a1c74df41aa8337f88415428db02f30c1e85f9d457c0c4563"),
(9,13,"517e472da19dd4a097582ca08975b13a07835dbbc874139a8b3e9fe80dfbb76e","605abe5f19d02744ef2f17582e2e9009cc490afa513cb0bb9379de643e205fb8","0728e98d65fb086b76f1d39c0ddea15273e0500e971894a4a03b129fea8553d8","81336e313eae511d98e4e6876ac095ec5b9cf7d386956e8ac6c95d56bdf482db"),
(13,17,"14bdbd554182cf7253993ba64699f26cad234c8c597426d8fbc8f3eafe1fb1d5","c93c1b70f8615afccf51e83ea17d99ba4c9a2952986f75d21aae1b22e181e52f","684cc744bec5feaa0d72c1a1d3d49721c5ae4658613c675b6a5765c3bc8c0ef7","4497f34f0afb8873ba2f99252f67a41b113f2eab82936ddc363bea27e84599df"),
(17,18,"58979ccdfad35705ae9069de7b370286c47be018a095c7c8a0341be470666803","c0fc7185c43fc1d7d307e4afe2f1b518ae95a2f4b5e21cd458b5950c6ec232b0","18461c4ea9cb7e66b2d577a28092a6088904538aa1db8ecb69f6b648af656545","8a5fd450be261d7888ad7df0aee2aef387e51b832f6c582a40fcdf70154cb803")]
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def fnv(s):
 h=2166136261
 for c in s:h=((h^ord(c))*16777619)&0xffffffff
 return f"{h:08x}"
def decode(s):
 assert s[:4]==b"dat\0" and struct.unpack_from("<I",s,8)[0]==len(s)-4
 m=s[12];out=bytearray();i=16
 while i<len(s):
  b=s[i];i+=1
  if b!=m:out.append(b);continue
  d=s[i];i+=1
  if d==m:out.append(m);continue
  l=s[i];i+=1;d-=d>m
  assert 0<d<=len(out) and l>0
  out.extend((out[-d:]*((l+d-1)//d))[:l])
 assert len(out)==struct.unpack_from("<I",s,4)[0]
 return bytes(out)
def idx(y):
 n=struct.unpack_from("<I",y)[0];base=16+32*n;pos=base;out={}
 assert base<=len(y)
 for i in range(n):
  e,name=struct.unpack_from("<I28s",y,16+32*i);e+=base;name=name.split(b"\0")[0].decode("ascii")
  assert pos<=e<=len(y) and name not in out;out[name]=(pos,e);pos=e
 assert pos==len(y);return out
def assets(y):return {n:y[p:e] for n,(p,e) in idx(y).items()}
def rebuild(y,changes):
 old=assets(y);assert set(changes)<=set(old)
 h=bytearray(y[:16+32*len(old)]);body=bytearray()
 for i,(n,b) in enumerate(old.items()):
  body.extend(changes.get(n,b));struct.pack_into("<I",h,16+32*i,len(body))
 z=bytes(h)+body;assert assets(z)=={**old,**changes};return z
def encode(s,y,exe):
 body=subprocess.run([str(exe),str(s[12])],input=y,stdout=subprocess.PIPE,check=True).stdout
 h=bytearray(s[:16]);struct.pack_into("<II",h,4,len(y),len(body)+12)
 out=bytes(h)+body;assert decode(out)==y;return out
def slot_rows(b,t):
 assert sha(b)==t["source_sha256"]
 assert struct.unpack_from("<II",b)==(t["count"],)*2
 rows=[]
 for i in range(t["count"]):
  for j,(o,c) in enumerate(t["fields"]):
   p=o+i*t["stride"];a,sep,pad=b[p:p+c].partition(b"\0")
   assert sep and not any(pad)
   if a:rows.append((i,j,p,c,a))
 assert [list(r[:4]) for r in rows]==[r[:4] for r in t["rows"]]
 assert fnv("\n".join(f"{i}\t{j}\t0x{p:X}\t{a.decode('cp932')}" for i,j,p,c,a in rows))==t["source_fields_fnv1a"]
 return rows
def variable(b,t):
 assert sha(b)==t["source_sha256"] and len(b)==t["original_size"]
 ms=list(re.finditer(b"[^\x00]+",b[8:]))
 old=[m.group() for m in ms];pos=[m.start()+8 for m in ms]
 assert len(old)==t["count"]==len(t["rows"])
 assert [[i,p] for i,p in enumerate(pos)]==[r[:2] for r in t["rows"]]
 assert fnv("\n".join(f"{i}\t0\t0x{p:X}\t{a.decode('cp932')}" for i,(p,a) in enumerate(zip(pos,old))))==t["source_fields_fnv1a"]
 def pack(strings):
  sep=bytes.fromhex(t["separator_hex"]);z=b[:8]+b"".join(s+sep for s in strings)
  return z+b"\0"*(-len(z)%t["alignment"])
 assert pack(old)==b
 new=[bytes.fromhex(r[2]) for r in t["rows"]]
 assert all(x and b"\0" not in x for x in new)
 z=pack(new);assert len(z)==t["output_size"]
 assert sha(z)=="e9266f6714339a627e14397d138804934a1d01a47754e15a0d506f998e86be88"
 same=sum(x==y for x,y in zip(old,new));return z,{"written":len(new)-same,"identical":same}
def patch_font(a,r):
 for n,h in r["source_font_hashes"].items():assert sha(a[n])==h
 raw=a["FontB0001.txp"]
 plane=np.frombuffer(raw[1040:],np.uint8).reshape(64,16,8,16).transpose(0,2,1,3).reshape(512,256)
 p=np.empty((512,512),np.uint8);p[:,::2]=plane&15;p[:,1::2]=plane>>4
 tiles=np.frombuffer(zlib.decompress(base64.b64decode(r["tiles_zlib_base64"]+"="*((-len(r["tiles_zlib_base64"]))%4),validate=True)),np.uint8).reshape(-1,14,7)
 assert len(tiles)==len(r["indices"])==len(r["metrics"])==42
 f=bytearray(a["fontB.fnt"]);d=bytearray(a["fontB.ftd"])
 for i,(ind,metric) in enumerate(zip(r["indices"],r["metrics"])):
  gid=r["first_glyph"]+i;q,j=divmod(gid,1296);row,c=divmod(j,36)
  tile=p[14*row:14*row+14,14*c:14*c+14];assert q==1 and not tile.any()
  tile[:,::2]=tiles[i]&15;tile[:,1::2]=tiles[i]>>4
  for buf,value in [(f,gid),(d,int(metric,16))]:
   assert struct.unpack_from("<H",buf,2*ind)[0]==0;struct.pack_into("<H",buf,2*ind,value)
 plane=p[:,::2]|(p[:,1::2]<<4)
 out={"fontB.fnt":bytes(f),"fontB.ftd":bytes(d),"FontB0001.txp":raw[:1040]+plane.reshape(64,8,16,16).transpose(0,2,1,3).tobytes()}
 assert {n:sha(b) for n,b in out.items()}==r["modified_font_hashes"];return out
def patch(s,base,plan,recipe,exe,use_variable):
 y=decode(s);a=assets(y);changes={};report={};conflicts=[];blocked=[]
 for t in plan["fixed"]:
  n=t["name"];b=base[n];slot_rows(b,t);v=a[n];assert len(v)==len(b)
  z=bytearray(v);allowed=set();counts={"written":0,"identical":0,"overflow":0,"variant_conflicts":0}
  for i,j,o,c,h,state in t["rows"]:
   if state=="overflow":counts["overflow"]+=1;blocked.append([n,i,j,o,c]);continue
   assert state in ("fits","identical")
   if v[o:o+c]!=b[o:o+c]:
    if state=="fits":counts["variant_conflicts"]+=1;conflicts.append([n,i,j,o,sha(v[o:o+c])])
    continue
   if state=="identical":counts["identical"]+=1;continue
   enc=bytes.fromhex(h);assert enc and len(enc)<c and b"\0" not in enc and b"\n" not in enc
   new=enc.ljust(c,b"\0");assert new!=b[o:o+c]
   assert not allowed.intersection(range(o,o+c));allowed.update(range(o,o+c));z[o:o+c]=new
   assert z[o:o+c].partition(b"\0")[0]==enc;counts["written"]+=1
  assert all(x==w or i in allowed for i,(x,w) in enumerate(zip(v,z)))
  changes[n]=bytes(z);report[n]={**counts,"original_sha256":sha(v),"patched_sha256":sha(z)}
 t=plan["variable"][0];n=t["name"];assert a[n]==base[n]
 if use_variable:changes[n],vcount=variable(a[n],t)
 else:vcount={"written":0,"identical":0,"isolated":t["count"]}
 changes.update(patch_font(a,recipe))
 z=rebuild(y,changes);out=encode(s,z,exe)
 assert rebuild(z,{n:a[n] for n in changes})==y
 return out,{"original_start_sha256":sha(s),"patched_start_sha256":sha(out),"original_raw_sha256":sha(y),"patched_raw_sha256":sha(z),"original_size":len(s),"patched_size":len(out),"fixed":report,"variable":vcount,"font_hashes":recipe["modified_font_hashes"],"variant_conflicts":conflicts,"overflow":blocked,"raw_reverse_verified":True,"lzs_roundtrip":True}
def edat_entries(b):
 assert b[:8]==b"NISPACK\0";count=struct.unpack_from("<I",b,12)[0];out={}
 for i in range(count):
  t=16+i*44;n,o,s,m=struct.unpack_from("<32sIII",b,t);n=n.split(b"\0")[0].decode("ascii")
  assert 16+44*count<=o<=o+s<=len(b) and n not in out;out[n]=(t,o,s,m)
 return out
def edat_replace(b,new):
 m=edat_entries(b);t,p,size,_=m["start_jp.lzs"];assert p+size==len(b)
 h=bytearray(b[:p]);struct.pack_into("<I",h,t+36,len(new));z=bytes(h)+new;nm=edat_entries(z)
 assert list(nm)==list(m)
 for n,(_,o,s,_) in m.items():
  if n!="start_jp.lzs":assert nm[n]==m[n] and z[o:o+s]==b[o:o+s]
 assert z[p:]==new
 h=bytearray(z[:p]);struct.pack_into("<I",h,t+36,size);assert bytes(h)+b[p:p+size]==b
 return z
def iso_members(path):
 with path.open("rb") as f:
  f.seek(16*2048);p=f.read(2048);assert p[:7]==b"\x01CD001\x01"
  def entry(b):
   lba,size=struct.unpack_from("<I",b,2)[0],struct.unpack_from("<I",b,10)[0]
   assert struct.unpack_from(">I",b,6)[0]==lba and struct.unpack_from(">I",b,14)[0]==size
   return b[33:33+b[32]].decode("ascii"),lba,size,b[25]
  def walk(lba,size,prefix):
   f.seek(lba*2048);b=f.read(size);i=0
   while i<size:
    n=b[i]
    if not n:i=(i//2048+1)*2048;continue
    name,l,s,flag=entry(b[i:i+n]);pos=lba*2048+i;i+=n
    if name in ("\0","\1"):continue
    name=prefix+"/"+name.split(";")[0]
    if flag&2:yield from walk(l,s,name)
    else:yield name,l,s,pos
  _,l,s,_=entry(p[156:156+p[156]]);return list(walk(l,s,""))
def extract_iso(path):
 rows=iso_members(path);p,l,size,pos=next(x for x in rows if x[0].upper().endswith("/START_JP.LZS"))
 with path.open("rb") as f:f.seek(l*2048);b=f.read(size)
 assert sha(b)==START_SHA
 return b,(p,l,size,pos),rows
def write_iso(src,dst,entry,new,rows):
 p,l,size,pos=entry;assert len(new)<=size
 shutil.copyfile(src,dst)
 with dst.open("r+b") as f:
  f.seek(l*2048);f.write(new);f.seek(pos+10);f.write(struct.pack("<I",len(new))+struct.pack(">I",len(new)))
 actual=iso_members(dst);assert actual==[(n,ll,len(new) if n==p else ss,pp) for n,ll,ss,pp in rows]
 with dst.open("rb") as f:f.seek(l*2048);assert f.read(len(new))==new
 # exact reverse on stream, from verified local source, without exporting proprietary backup
 a=hashlib.sha256();posn=0;intervals=sorted([(l*2048,l*2048+len(new)),(pos+10,pos+18)])
 with dst.open("rb") as f,src.open("rb") as g:
  for lo,hi in intervals:
   assert lo>=posn
   while posn<lo:
    b=f.read(min(4<<20,lo-posn));assert b;a.update(b);posn+=len(b)
   g.seek(lo);a.update(g.read(hi-lo));f.seek(hi);posn=hi
  for b in iter(lambda:f.read(4<<20),b""):a.update(b)
 assert a.hexdigest()==ISO_SHA
 return file_sha(dst)
def main():
 if not __debug__:raise RuntimeError("Do not run with python -O")
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("iso",type=P);ap.add_argument("dlc",type=P);ap.add_argument("out",type=P)
 ap.add_argument("--recipe",type=P,default=HERE/"font_recipe.json")
 ap.add_argument("--accept-runtime-regression",action="store_true",required=True,help="acknowledge observed title-menu regression in both candidates")
 ap.add_argument("--experimental-variable",action="store_true",help="known title menu text-selection regression; for debugging only")
 ap.add_argument("--no-iso",action="store_true",help="write only START, EDAT and QA")
 a=ap.parse_args();assert not a.out.exists()
 assert file_sha(a.iso)==ISO_SHA
 pb=(a.dlc/"PARAM.PBP").read_bytes();assert sha(pb)==PBP_SHA
 plan_bytes=(HERE/"system_plan.json").read_bytes();assert sha(plan_bytes)==PLAN_SHA
 plan=json.loads(plan_bytes);recipe=json.loads(a.recipe.read_text())
 s,entry,rows=extract_iso(a.iso);base=assets(decode(s))
 a.out.mkdir(parents=True);d=a.out/"DLC";d.mkdir()
 with tempfile.TemporaryDirectory() as tmp:
  exe=P(tmp)/"lzs";subprocess.run(["g++","-O3","-std=c++17",str(HERE/"compress.cpp"),"-o",str(exe)],check=True)
  z,qa=patch(s,base,plan,recipe,exe,a.experimental_variable)
  if a.experimental_variable:assert sha(z)==BASE_OUT
  (a.out/"START_JP.LZS").write_bytes(z)
  def one(v):
   lo,hi,hs,he,ht,het=v;names=[f"DL_JP_{i:02d}.EDAT" for i in range(lo,hi)]
   originals=[(a.dlc/n).read_bytes() for n in names]
   assert all(sha(b)==he and b==originals[0] for b in originals)
   b=originals[0];_,o,size,_=edat_entries(b)["start_jp.lzs"];s=b[o:o+size];assert sha(s)==hs
   z,q=patch(s,base,plan,recipe,exe,a.experimental_variable)
   if a.experimental_variable:assert sha(z)==ht
   new=edat_replace(b,z)
   if a.experimental_variable:assert sha(new)==het
   for n in names:(d/n).write_bytes(new)
   return {**q,"files":names,"original_edat_sha256":he,"patched_edat_sha256":sha(new),"edat_reverse_with_local_source":True}
  with ThreadPoolExecutor(max_workers=3) as pool:dlc=list(pool.map(one,VARIANTS))
 (d/"PARAM.PBP").write_bytes(pb)
 manifest={"version":"V93-S01","original_iso_sha256":ISO_SHA,"plan_sha256":PLAN_SHA,"base":qa,"dlc_variants":dlc,"param_pbp_sha256":PBP_SHA,"experimental_variable":a.experimental_variable,"engine_verified":False,"status":"static, partial localization; not a release"}
 if not a.no_iso:
  manifest["patched_iso_sha256"]=write_iso(a.iso,a.out/"Disgaea2_V93_S01_TEST.iso",entry,z,rows)
  manifest["iso_reverse_with_local_source"]=True
 (a.out/"QA.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
 print(json.dumps({"base":qa["patched_start_sha256"],"iso":manifest.get("patched_iso_sha256"),"edat":sum(len(q["files"]) for q in dlc)},indent=2))
if __name__=="__main__":main()
