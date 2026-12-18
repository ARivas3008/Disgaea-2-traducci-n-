import pathlib,struct,hashlib,subprocess,re,concurrent.futures,json,sys,os
from collections import Counter
p=pathlib.Path(__file__).parent
src=(p.parent/'MOV00.pmf').read_bytes()
raw=p/'edited.yuv'; fs=480*272*3//2
assert len(src)%2048==0 and src[:4]==b'PSMF'
def sha(x):return hashlib.sha256(x).hexdigest()
def parse(z):
 q=14+(z[13]&7)
 while q+6<=2048 and z[q:q+3]==b'\0\0\1':
  t=z[q+3];n=int.from_bytes(z[q+4:q+6],'big');assert q+6+n<=2048
  yield q,t,n
  q+=6+n
 assert q==2048
def time(s):return ((s[0]>>1&7)<<30)|(int.from_bytes(s[1:3],'big')>>1<<15)|(int.from_bytes(s[3:5],'big')>>1)
def pts(x,prefix=2):
 return bytes([prefix<<4 | ((x>>30)&7)<<1 | 1, (x>>22)&255,((x>>15)&127)<<1|1,(x>>7)&255,(x&127)<<1|1])
sectors=[src[i:i+2048] for i in range(0,len(src),2048)]
groups=[];fr=0
for i,z in enumerate(sectors[1:],1):
 if z[14:18]==b'\0\0\1\xbb':
  packets=list(parse(z));q,t,n=next(x for x in packets if x[1]==191);h=z[q+6:q+6+n];cnt=int.from_bytes(h[16:18],'big');sizes=[int.from_bytes(h[18+4*j:22+4*j],'big')&0x7fffff for j in range(cnt)]
  groups.append(dict(i=i,frame=fr,n=cnt,bf=q,bl=n,sizes=sizes));fr+=cnt
assert fr==3300
for g,e in zip(groups,groups[1:]+[dict(i=len(sectors))]):
 g['end']=e['i'];g['slots']=[];g['orgsize']=0
 for i in range(g['i'],g['end']):
  z=sectors[i];packets=list(parse(z))
  for q,t,n in packets:
   if t==224:g['slots'].append((i,q));g['orgsize']+=n-3-z[q+8]
 assert g['orgsize']==sum(g['sizes'])
# new groups: warning MP4 candidate includes polished warning; subtitles provided, only edited time span.
target=[g for g in groups if g['frame']<174 or (g['frame']+g['n']>int(34.87*30000/1001) and g['frame']<int(95.31*30000/1001)+1)]
def chunks(g):
 with open(raw,'rb') as f:f.seek(g['frame']*fs);a=f.read(g['n']*fs)
 assert len(a)==g['n']*fs
 for q in [18,22,26,30,34,38,42,46,50]:
  b=subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pixel_format','yuv420p','-video_size','480x272','-framerate','30000/1001','-i','pipe:0','-frames:v',str(g['n']),'-an','-c:v','libx264','-threads','1','-profile:v','main','-level:v','2.1','-preset','fast','-crf',str(q),'-x264-params','aud=1:repeat-headers=1:bframes=0:ref=1:keyint=300:min-keyint=300:scenecut=0:vbv-maxrate=1800:vbv-bufsize=1200:force-cfr=1:nal-hrd=vbr:pic-struct=1','-f','h264','pipe:1'],input=a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
  # x264 AUD is first NAL of each access unit.
  idx=[m.start() for m in re.finditer(b'\x00\x00\x00\x01\x09',b)];assert len(idx)==g['n'] and idx[0]==0,(len(idx),g['n'])
  frames=[b[s:e] for s,e in zip(idx,idx[1:]+[len(b)])]
  # Reserve a fresh PES boundary for groups of 16 frames. Each transition
  # may lose at most a pack and must have room for PTS and DTS.
  slots=g['slots'];ptr=0;pack={}
  groups16=[frames[j:j+16] for j in range(0,len(frames),16)]
  ok=True
  for k,frs in enumerate(groups16):
   data=b''.join(frs);pos=0;first=True
   while pos<len(data):
    if ptr>=len(slots):ok=False;break
    i,o=slots[ptr];ptr+=1
    # 14 bytes as original PTS/DTS; 9 bytes for continuation. Optional fill uses header stuffing.
    if first:
     t=90000+3003*(g['frame']+k*16)
     optional=pts(t,3)+pts(t,1);fl=0xc0
     if k==0:
      oi,oq=g['slots'][0];z=sectors[oi];assert z[oq+7]==0xc1 and z[oq+8]==13
      optional+=z[oq+19:oq+22];fl=0xc1
    else:optional=b'';fl=0
    cap=2048-o-9-len(optional);take=min(cap,len(data)-pos);space=cap-take
    # use PES header stuffing if spare below minimum padding packet
    stuff=space if 0<space<6 else 0;optional+=b'\xff'*stuff
    payload=data[pos:pos+take];pos+=take
    body=bytes([0x81,fl,len(optional)])+optional+payload
    pes=b'\0\0\1\xe0'+len(body).to_bytes(2,'big')+body
    rem=2048-o-len(pes)
    if rem:assert rem>=6;pes+=b'\0\0\1\xbe'+(rem-6).to_bytes(2,'big')+b'\xff'*(rem-6)
    assert len(pes)==2048-o
    pack[i]=(o,pes);first=False
   if not ok:break
  if ok:
   for i,o in slots[ptr:]:
    rem=2048-o;pack[i]=(o,b'\0\0\1\xbe'+(rem-6).to_bytes(2,'big')+b'\xff'*(rem-6))
   total=len(b)
   # Frame sizes remain within the PSMF private-stream-2 size fields.
   for x in frames:assert len(x)<0x800000
   return g,frames,pack,q,total
 raise RuntimeError(('cannot fit native group',g['frame'],g['orgsize'],len(b)))
out=sectors.copy();result=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for g,frames,pack,q,n in pool.map(chunks,target):
  for i,(o,pes) in pack.items():out[i]=out[i][:o]+pes
  i=g['i'];o=g['bf']+6;z=bytearray(out[i])
  for j,f in enumerate(frames):
   a=o+18+j*4;old=int.from_bytes(z[a:a+4],'big');z[a:a+4]=((old&0xff800000)|len(f)).to_bytes(4,'big')
  out[i]=bytes(z);result.append(dict(frame=g['frame'],frames=g['n'],crf=q,original_video_bytes=g['orgsize'],encoded_video_bytes=n))
  print(result[-1],flush=True)
# Exact audio sectors and pack SCR preserved.
for i,(a,b) in enumerate(zip(sectors,out)):
 if i==0:assert a==b;continue
 assert a[:14]==b[:14]
 if any(t==189 for _,t,_ in parse(a)):assert a==b
 assert len(b)==2048;list(parse(b))
final=b''.join(out);assert len(final)==len(src)
(p/'MOV00_ES.pmf').write_bytes(final)
(p/'mux_report.json').write_text(json.dumps(dict(original=sha(src),modified=sha(final),groups=66,edited_groups=result,original_audio_sectors=sum(any(t==189 for _,t,_ in parse(a)) for a in sectors[1:]),frame_count=3300),indent=2))
print('output',sha(final))
