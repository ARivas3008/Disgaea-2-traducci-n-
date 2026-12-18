#!/usr/bin/env python3
"""Overlay the previously supplied Spanish subtitle tracks; retain native PMF sector layout."""
import pathlib,struct,hashlib,subprocess,re,concurrent.futures,json,sys,os,math,tempfile
from audit_pmf import parse,getgroups
from PIL import ImageFont
P=pathlib.Path(__file__).resolve().parent
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def sha(x):return hashlib.sha256(x).hexdigest()
def pts(x,prefix=2):
 return bytes([prefix<<4 | ((x>>30)&7)<<1 | 1,(x>>22)&255,((x>>15)&127)<<1|1,(x>>7)&255,(x&127)<<1|1])
def sec(s):
 h,m,a=s.replace(',','.').split(':');return int(h)*3600+int(m)*60+float(a)
def stamp(s):
 v=round(s*100);return f'{v//360000}:{v//6000%60:02}:{v//100%60:02}.{v%100:02}'
def srt(path):
 for b in re.split(r'\n\s*\n',path.read_text(encoding='utf-8-sig').strip()):
  a=b.splitlines();t0,t1=a[1].split(' --> ');yield sec(t0),sec(t1),' '.join(a[2:])
def ass(path,entries,w,h):
 size=18 if w==480 else 9; margin=14 if w==480 else 5; vert=10 if w==480 else 4
 f=ImageFont.truetype(FONT,size); rows=[];qa=[]
 header=f'''[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ES,DejaVu Sans,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,{1.5 if w==480 else 0.7},0,2,{margin},{margin},{vert},1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 for a,b,t in entries:
  lines=['']
  for word in t.split():
   n=(lines[-1]+' '+word).strip()
   if f.getlength(n)>w-2*margin-4 and lines[-1]:lines.append(word)
   else:lines[-1]=n
  assert max(f.getlength(l) for l in lines)<=w-2*margin-4,(t,lines)
  assert len(lines)*(size+5)<h-2*vert
  assert ' '.join(lines)== ' '.join(t.split())
  txt=r'\N'.join(l.replace('{',r'\{').replace('}',r'\}') for l in lines)
  rows.append(f'Dialogue: 0,{stamp(a)},{stamp(b)},ES,,0,0,0,,{txt}')
  qa.append(dict(start=a,end=b,lines=lines,max_width=round(max(f.getlength(l) for l in lines),2),chars_per_second=round(len(t)/(b-a),1)))
 path.write_text(header+'\n'.join(rows)+'\n')
 return qa
def ffpts(file):
 p=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','frame=best_effort_timestamp','-of','csv=p=0',str(file)],capture_output=True,text=True,check=True)
 if p.stderr.strip():raise ValueError(p.stderr)
 return [int(x.split(',')[0]) for x in p.stdout.splitlines() if re.match(r'^[0-9]+',x)]
def process(name):
 srcpath=P/'pmf'/f'{name}.PMF'; src=srcpath.read_bytes();assert src[:4]==b'PSMF' and len(src)%2048==0
 sectors=[src[i:i+2048] for i in range(0,len(src),2048)]
 groups,frames_total=getgroups(sectors)
 w,h=(144,80) if name=='ICON1' else (480,272);fs=w*h*3//2
 entries=list(srt(P/'srt'/f'{name}.es.srt'));qa=ass(P/'srt'/f'{name}.ass',entries,w,h)
 target=[g for g in groups if any(g['frame']*1001/30000<b and (g['frame']+g['n'])*1001/30000>a for a,b,t in entries)]
 # Decode native frames with subtitles, no audio action. Store only one movie's raw data.
 raw=P/f'{name}.raw'
 ff=['ffmpeg','-nostdin','-v','error','-threads','3','-i',str(srcpath),'-map','0:v:0','-vf',f'ass={P/"srt"/(name+".ass")}','-an','-pix_fmt','yuv420p','-vsync','0','-f','rawvideo','-y',str(raw)]
 subprocess.run(ff,check=True)
 assert raw.stat().st_size==frames_total*fs,(name,raw.stat().st_size,frames_total*fs)
 def chunks(g):
  with raw.open('rb') as f:f.seek(g['frame']*fs);a=f.read(g['n']*fs)
  assert len(a)==g['n']*fs
  for crf in [18,22,26,30,34,38,42,46,50,54]:
   # Enforce independent GOPs, same profile, dimensions and rate as JP.
   b=subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pixel_format','yuv420p','-video_size',f'{w}x{h}','-framerate','30000/1001','-i','pipe:0','-frames:v',str(g['n']),'-an','-c:v','libx264','-threads','1','-profile:v','main','-level:v','2.1','-preset','fast','-crf',str(crf),'-x264-params','aud=1:repeat-headers=1:bframes=0:ref=1:keyint=300:min-keyint=300:scenecut=0:vbv-maxrate=1800:vbv-bufsize=1200:force-cfr=1:nal-hrd=vbr:pic-struct=1','-f','h264','pipe:1'],input=a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
   idx=[m.start() for m in re.finditer(b'\x00\x00\x00\x01\x09',b)];assert len(idx)==g['n'] and idx[0]==0,(name,len(idx),g['n'])
   frames=[b[s:e] for s,e in zip(idx,idx[1:]+[len(b)])]
   slots=g['slots'];ptr=0;pack={};ok=True
   for k in range(0,len(frames),16):
    data=b''.join(frames[k:k+16]);pos=0;first=True
    while pos<len(data):
     if ptr>=len(slots):ok=False;break
     i,o=slots[ptr];ptr+=1
     if first:
      t=90000+3003*(g['frame']+k);optional=pts(t,3)+pts(t,1);fl=0xc0
      if k==0:
       oi,oq=slots[0];z=sectors[oi];assert z[oq+7]==0xc1 and z[oq+8]==13
       optional+=z[oq+19:oq+22];fl=0xc1
     else:optional=b'';fl=0
     cap=2048-o-9-len(optional);take=min(cap,len(data)-pos);space=cap-take
     optional+=b'\xff'*(space if 0<space<6 else 0)
     payload=data[pos:pos+take];pos+=take
     body=bytes([0x81,fl,len(optional)])+optional+payload
     pes=b'\0\0\1\xe0'+len(body).to_bytes(2,'big')+body
     rem=2048-o-len(pes)
     if rem:assert rem>=6;pes+=b'\0\0\1\xbe'+(rem-6).to_bytes(2,'big')+b'\xff'*(rem-6)
     assert len(pes)==2048-o;pack[i]=(o,pes);first=False
    if not ok:break
   if ok:
    for i,o in slots[ptr:]:
     rem=2048-o;pack[i]=(o,b'\0\0\1\xbe'+(rem-6).to_bytes(2,'big')+b'\xff'*(rem-6))
    return g,frames,pack,crf,len(b)
  raise RuntimeError(('cannot fit native group',name,g['frame'],g['orgsize'],len(b)))
 out=sectors.copy();result=[]
 try:
  with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
   for g,frames,pack,crf,n in pool.map(chunks,target):
    for i,(o,pes) in pack.items():out[i]=out[i][:o]+pes
    i=g['i'];o=g['bf']+6;z=bytearray(out[i])
    for j,f in enumerate(frames):
     a=o+18+j*4;old=int.from_bytes(z[a:a+4],'big');z[a:a+4]=((old&0xff800000)|len(f)).to_bytes(4,'big')
    out[i]=bytes(z);result.append(dict(frame=g['frame'],frames=g['n'],crf=crf,original_video_bytes=g['orgsize'],encoded_video_bytes=n))
    print(name,result[-1],flush=True)
 finally:raw.unlink(missing_ok=True)
 audio=0
 for i,(a,b) in enumerate(zip(sectors,out)):
  if i==0:assert a==b;continue
  assert a[:14]==b[:14]
  if any(t==189 for _,t,_ in parse(a)):assert a==b;audio+=1
  assert len(b)==2048;list(parse(b))
 final=b''.join(out);assert len(final)==len(src)
 dest=P/'pmf'/f'{name}_ES.PMF';dest.write_bytes(final)
 # Compare decoded presentation timestamps and frame totals EXACTLY.
 origpts=ffpts(srcpath);newpts=ffpts(dest)
 assert len(origpts)==frames_total and origpts==newpts,(name,len(origpts),len(newpts),next(((i,a,b) for i,(a,b) in enumerate(zip(origpts,newpts)) if a!=b),None))
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dest),'-map','0:v:0','-f','null','-'],check=True)
 report=dict(name=name,original=sha(src),modified=sha(final),groups=len(groups),edited_groups=result,original_audio_sectors=audio,frame_count=frames_total,exact_pts=True,decoded_without_error=True,subtitle_count=len(entries),subtitle_qa=qa)
 (P/'pmf'/f'{name}_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
 print('PASS',name,len(entries),len(target),frames_total,sha(final),flush=True)
if __name__=='__main__':
 for name in sys.argv[1:]:
  process(name)
