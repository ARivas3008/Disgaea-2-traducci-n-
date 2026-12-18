#!/usr/bin/env python3
"""Verify PSMF content structure and actual decoded frame timeline."""
import pathlib,sys,json,hashlib,subprocess,re
from audit_pmf import parse,getgroups
def sha(x):return hashlib.sha256(x).hexdigest()
def split(x):return [x[i:i+2048] for i in range(0,len(x),2048)]
def pts(path):
 r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp','-of','csv=p=0',path],text=True,capture_output=True,check=True)
 assert not r.stderr
 return [int(x) for x in re.findall(r'^\d+',r.stdout,re.M)]
pa,pb=map(pathlib.Path,sys.argv[1:3]);x=pa.read_bytes();y=pb.read_bytes();assert len(x)==len(y)==15771648
s,t=split(x),split(y);g,n=getgroups(s);h,m=getgroups(t);assert n==m==3300 and len(g)==len(h)==66
assert s[0]==t[0];audio=0;checked=0
for i,(j,k) in enumerate(zip(s[1:],t[1:]),1):
 assert j[:14]==k[:14]
 if any(z==189 for q,z,b in parse(j)):assert j==k;audio+=1
 if True:
  assert list(parse(j))==list(parse(k))
  for q,z,b in parse(j):
   if z==224:
    if j[q+7]&0xc0==0xc0:
     assert j[q:q+14]==k[q:q+14] and j[q+19:q+9+j[q+8]]==k[q+19:q+9+k[q+8]]
    else:assert j[q:q+9+j[q+8]]==k[q:q+9+k[q+8]]
    checked+=1
   elif z!=191:assert j[q:q+6+b]==k[q:q+6+b]
assert audio==886 and pts(str(pa))==pts(str(pb))
from repair_uniform import stream
sps=set()
for z in h:
 for nal in re.split(b'\x00\x00\x00?\x01',stream(t,z)):
  if nal and nal[0]&31==7:sps.add(nal)
assert len(sps)==1, len(sps)
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(pb),'-map','0:v','-f','null','-'],check=True)
print(json.dumps(dict(frames=n,audio_sectors=audio,pts_exact=True,sps_unique=len(sps),length_seconds=110.11,native_video_pes_checked=checked,sha_original=sha(x),sha_final=sha(y)),indent=2))
