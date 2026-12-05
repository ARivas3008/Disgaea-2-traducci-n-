#!/usr/bin/env python3
"""Propagate two exactly matching START atlas edits to five JP DLC variants."""
import argparse,base64,hashlib,json,struct,subprocess,tempfile,zlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import extraer_atlas as ea
from auditar_iso import lzs,u32
def sha7(b):return hashlib.sha256(b).hexdigest()
def members7(b):
 n=struct.unpack_from("<I",b)[0];base=16+32*n;prev=0;out={}
 for i in range(n):
  end=struct.unpack_from("<I",b,16+32*i)[0];name=b[20+32*i:48+32*i].split(b"\0")[0].decode()
  assert prev<=end<=len(b)-base and name not in out
  out[name]=(base+prev,base+end);prev=end
 assert base+prev==len(b);return out
def find_start7(b):
  for i in range(struct.unpack_from("<I",b,12)[0]):
   p=16+i*44
   if b[p:p+32].split(b"\0")[0].lower()==b"start_jp.lzs":return struct.unpack_from("<II",b,p+32)
  raise ValueError("missing START")
def get_planes7(start):
  dec=lzs(start);s,e=members7(dec)['anm0000.dat'];an=dec[s:e];lst=[]
  for k,off,b in ea.blocks(an):
   ps,ts=ea.extract(b)
   for ti,(po,w,h,bit,sw,raw) in enumerate(ts):
    lst.append((k,ti,s+off+po,raw,sha7(b''.join(pa for _,pa in ps))))
  return dec,lst
def xor7(a,b):
 assert len(a)==len(b)
 return bytes(x^y for x,y in zip(a,b))
def enc7(x):return base64.b64encode(zlib.compress(x,9)).decode()
def boundaries_near(x,lo,hi):
 key=u32(x,12);p=16;d=0;bs=[]
 while p<len(x):
  if d>=lo:bs.append((d,p))
  if d>hi:break
  c=x[p];p+=1
  if c!=key:d+=1
  else:
   dd=x[p];p+=1
   if dd==key:d+=1
   else:d+=x[p];p+=1
 return bs

def apply_range(b,r):
    assert sha7(b)==r["sha256_original"]
    d=zlib.decompress(base64.b64decode(r["xor_zlib_base64"],validate=True))
    assert len(b)==r["size"]==len(d)
    n=xor7(b,d);assert sha7(n)==r["sha256_modified"]
    return n
def localize(old,original_dec,target_dec,lo,hi,encoder):
    for padding in [128,1024,4096,16384,65536]:
        bd=boundaries_near(old,max(0,lo-padding-512),min(len(original_dec),hi+padding+512))
        d0,c0=max((d,c) for d,c in bd if d<=max(0,lo-padding))
        d1,c1=min((d,c) for d,c in bd if d>=min(len(original_dec),hi+padding))
        pref=min(254,d0)
        assert original_dec[:d0]==target_dec[:d0] and original_dec[d1:]==target_dec[d1:]
        with tempfile.TemporaryDirectory() as t:
            a=Path(t)/"in";b=Path(t)/"out";a.write_bytes(target_dec[d0-pref:d1])
            p=subprocess.run([str(encoder.resolve()),str(a),str(b),str(u32(old,12)),str(c1-c0+16),str(pref)],capture_output=True)
            if p.returncode:continue
            repl=b.read_bytes()
        res=old[:c0]+repl+old[c1:]
        assert len(res)==len(old) and lzs(res)==target_dec
        return res
    raise ValueError("localized compression failed")
def make(iso,patch,dlc02,files,encoder):
    with iso.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==patch["iso_sha256"]=="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
        off,size=511639552,5012594
        f.seek(off);start=f.read(size)
    target=bytearray(start)
    for r in patch["records"]:
        if off<=r["offset"]<off+size:
            o=r["offset"]-off;target[o:o+r["size"]]=apply_range(bytes(target[o:o+r["size"]]),r)
    _,origplanes=get_planes7(start);_,newplanes=get_planes7(bytes(target))
    want=[]
    for k,ti in [(69,0),(72,1)]:
        a=next(x for x in origplanes if x[:2]==(k,ti));b=next(x for x in newplanes if x[:2]==(k,ti))
        assert a[:3]==b[:3] and a[4]==b[4] and a[3]!=b[3]
        want.append((a[3],b[3],a[4]))
    records=[]
    for r in dlc02["records"]:
        b=files[r["files"][0]]
        assert all(sha7(files[n])==r["sha256_original"] and len(files[n])==r["size"] for n in r["files"])
        delta=zlib.decompress(base64.b64decode(r["xor_zlib_base64"],validate=True));o=r["offset"];hi=o+r["length"]
        v=b[:o]+xor7(b[o:hi],delta)+b[hi:];assert sha7(v)==r["sha256_modified"]
        st,sz=find_start7(v);sc=v[st:st+sz];de,pls=get_planes7(sc);oldde=de
        for raw,newraw,ph in want:
            matches=[x for x in pls if x[3]==raw and x[4]==ph];assert len(matches)==1
            _,_,pos,_,_=matches[0];assert de[pos:pos+len(raw)]==raw
            dest=de[:pos]+newraw+de[pos+len(raw):]
            sc=localize(sc,de,dest,pos,pos+len(raw),encoder);de=dest
        assert len(sc)==sz and lzs(sc)==de
        mm=members7(de);assert mm==members7(oldde)
        assert [n for n,(s,e) in mm.items() if de[s:e]!=oldde[s:e]]==["anm0000.dat"]
        y=v[:st]+sc+v[st+sz:];dx=xor7(b,y)
        a0=next(i for i,x in enumerate(dx) if x);a1=len(dx)-next(i for i,x in enumerate(reversed(dx)) if x)
        records.append(dict(files=r["files"],size=len(b),sha256_original=sha7(b),sha256_modified=sha7(y),offset=a0,length=a1-a0,changed_bytes=sum(x!=0 for x in dx),xor_zlib_base64=enc7(dx[a0:a1])))
    return dict(format="D2-DLC-XOR-2",game="ULJS00183",records=records,pbp=dlc02["pbp"])
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("iso",type=Path);p.add_argument("base_patch",type=Path);p.add_argument("dlc02",type=Path)
    p.add_argument("source",type=Path);p.add_argument("output",type=Path);p.add_argument("--encoder",type=Path,required=True)
    a=p.parse_args();j=json.loads(a.dlc02.read_text());patch=json.loads(a.base_patch.read_text())
    files={n:(a.source/n).read_bytes() for r in j["records"] for n in r["files"]}
    result=make(a.iso,patch,j,files,a.encoder)
    with a.output.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write("\n")
