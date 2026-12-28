#!/usr/bin/env python3
"""A09AP: generalize the A08Z native PES placement correction to all PMF.
Inputs are the user's local original and edited ISO. No video/audio assets in source.
"""
import pathlib,sys,struct,json,hashlib,mmap,re,subprocess,concurrent.futures,collections,math
R=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(R/'prior'));from audit_pmf import parse,getgroups;from repair_pmf import pts,split,frames,segments,fill_frames
from dynamic_fit import adaptive_fill
sys.path.insert(0,str(R.parent));from audit_charhelp import iso_files
sha=lambda x:hashlib.sha256(x).hexdigest()
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55';AO='9722e1bce7f5d936204057b9aca8b736100dbd63546d060a0a37cdc2d8d4166e'

def packpts(v,prefix):return bytes([prefix<<4|((v>>30)&7)<<1|1,(v>>22)&255,((v>>15)&127)<<1|1,(v>>7)&255,(v&127)<<1|1])
def scr(z):return ((z[4]>>3&7)<<30)|((z[4]&3)<<28)|(z[5]<<20)|((z[6]>>3&31)<<15)|((z[6]&3)<<13)|(z[7]<<5)|(z[8]>>3&31)
def anchor(s,g):return [(i,q,pts(s[i][q+9:q+14])) for i,q in g['slots'] if s[i][q+7]&0x80]
def aud_split(b,n):
 idx=[m.start() for m in re.finditer(b'\x00\x00\x00\x01\x09',b)];assert len(idx)==n and idx[0]==0,(len(idx),n);return [b[s:e] for s,e in zip(idx,idx[1:]+[len(b)])]
def strip_filler(au):
 # Remove filler_data NAL and pure user_data_unregistered SEI (encoder comment) only.
 # Pic timing, buffering period, parameter sets and all picture NALs are retained.
 starts=list(re.finditer(rb'\x00\x00\x00?\x01',au));assert starts and starts[0].start()==0
 out=[]
 for j,m in enumerate(starts):
  end=starts[j+1].start() if j+1<len(starts) else len(au);t=au[m.end()]&31
  if t==12:continue
  if t==6:
   rbsp=au[m.end()+1:end].replace(b'\0\0\3',b'\0\0');i=0;types=[]
   while i<len(rbsp) and rbsp[i:]!=b'\x80':
    pt=0;sz=0
    while i<len(rbsp) and rbsp[i]==255:pt+=255;i+=1
    if i==len(rbsp):break
    pt+=rbsp[i];i+=1
    while i<len(rbsp) and rbsp[i]==255:sz+=255;i+=1
    if i==len(rbsp):break
    sz+=rbsp[i];i+=1;types.append(pt);i+=sz
   if types and all(x==5 for x in types) and rbsp[i:]==b'\x80':continue
  out.append(au[m.start():end])
 return b''.join(out)
def run(cmd,data):
 p=subprocess.run(cmd,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
 assert not p.stderr.strip(),p.stderr[:2000];return p.stdout
def decode(ff,w,h,n):
 raw=run(['ffmpeg','-nostdin','-v','error','-xerror','-f','h264','-threads','1','-i','pipe:0','-map','0:v:0','-vsync','0','-pix_fmt','yuv420p','-f','rawvideo','pipe:1'],b''.join(ff));assert len(raw)==w*h*3//2*n,(len(raw),w,h,n);return raw
def encode(raw,w,h,n,crf):
 return aud_split(run(['ffmpeg','-nostdin','-v','error','-f','rawvideo','-pixel_format','yuv420p','-video_size',f'{w}x{h}','-framerate','30000/1001','-i','pipe:0','-frames:v',str(n),'-an','-c:v','libx264','-threads','1','-profile:v','main','-level:v','2.1','-preset','fast','-crf',str(crf),'-x264-params','aud=1:repeat-headers=1:bframes=0:ref=1:keyint=300:min-keyint=300:scenecut=0:vbv-maxrate=1800:vbv-bufsize=1200:force-cfr=1:nal-hrd=vbr:pic-struct=1','-f','h264','pipe:1'],raw),n)
def quality(x,y):
 import numpy as np
 a=np.frombuffer(x,np.uint8).astype(np.float32);b=np.frombuffer(y,np.uint8).astype(np.float32);mse=float(np.mean((a-b)**2));return None if mse==0 else round(10*math.log10(65025/mse),3)
def repair(name,src,prev):
 a,b=split(src),split(prev);ag,n=getgroups(a);bg,m=getgroups(b);assert n==m and [(g['i'],g['end'],g['n']) for g in ag]==[(g['i'],g['end'],g['n']) for g in bg];assert a[0]==b[0]
 targets=[(j,h) for j,h in zip(ag,bg) if anchor(a,j)!=anchor(b,h) or any(list(parse(a[i]))!=list(parse(b[i])) for i in range(j['i'],j['end']))];w,h=(144,80) if name=='ICON1.PMF' else (480,272)
 def process(pair):
  g,k=pair;seg,slack=segments(a,g);current=frames(b,k);ff=current;crf=None;mode='AU_exact';mapped=seg;fitted=fill_frames(ff,g['sizes'],seg,slack)
  if fitted is None:
   ff=[strip_filler(x) for x in current];fitted=fill_frames(ff,g['sizes'],seg,slack);mode='remove_nonvisual_nals'
  if fitted is None:
   ad=adaptive_fill(ff,g['sizes'],seg,12)
   if ad:ff0,pads0,mapped=ad;fitted=(ff0,pads0);mode='AU_exact_retimed_anchors'
  if fitted is None:
   raw=decode(current,w,h,g['n']);mode='reencode_existing_frames'
   for crf in [16,19,22,25,28,31,34,37,40,43,46,49,52]:
    ff=[strip_filler(x) for x in encode(raw,w,h,g['n'],crf)];fitted=fill_frames(ff,g['sizes'],seg,slack);mapped=seg
    if fitted is not None:break
    ad=adaptive_fill(ff,g['sizes'],seg,12)
    if ad:ff0,pads0,mapped=ad;fitted=(ff0,pads0);break
   if fitted is None:raise RuntimeError(('no native budget',name,g['frame']))
  anchor_map={ (i,q):90000+3003*(g['frame']+u) for (i,q,_),(u,v) in zip(anchor(a,g),mapped)}
  ff,pads=fitted;payload=b''.join(ff);assert len(payload)==g['orgsize'];out={};p=0
  for i,q in g['slots']:
   z=a[i];off=q+9+z[q+8];end=q+6+int.from_bytes(z[q+4:q+6],'big');nn=end-off;v=bytearray(z[:off]+payload[p:p+nn]+z[end:]);p+=nn
   # Affected groups from A09J use bframes=0; verify by decoding pre/post, and normalize DTS to PTS.
   if z[q+7]&0x80:
    newpts=anchor_map[i,q];oldpts=pts(z[q+9:q+14]);assert newpts>=scr(z) or oldpts<scr(z),(name,g['frame'],newpts,scr(z));v[q+9:q+14]=packpts(newpts,3 if z[q+7]&0x40 else 2)
    if z[q+7]&0x40:v[q+14:q+19]=packpts(newpts,1)
   out[i]=bytes(v)
  assert p==len(payload);i=g['i'];q=g['bf']+6;z=bytearray(out[i]);
  for j,f in enumerate(ff):
   k=q+18+j*4;v=int.from_bytes(z[k:k+4],'big');z[k:k+4]=((v&0xff800000)|len(f)).to_bytes(4,'big')
  out[i]=bytes(z)
  # Verify decoded pictures for each group. Non-reencoded groups have identical YUV video frame bytes.
  dec_before=raw if mode=='reencode_existing_frames' else decode(current,w,h,g['n']);dec_after=decode(ff,w,h,g['n']);psnr=quality(dec_before,dec_after)
  if mode!='reencode_existing_frames':assert dec_before==dec_after,(name,g['frame'],'filler changed pictures')
  info={'frame':g['frame'],'frames':g['n'],'mode':mode,'crf':crf,'native_pes':len(g['slots']),'filler_bytes':sum(pads),'decoded_frame_bytes_equal':dec_before==dec_after,'psnr_db':psnr,'max_pts_anchor_shift_frames':max(abs(x[0]-y[0]) for x,y in zip(seg,mapped)),'pts_anchor_changes':sum(x[0]!=y[0] for x,y in zip(seg,mapped))};print(name,info,flush=True);return out,info
 out=b.copy();report=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for sectors,info in pool.map(process,targets):
   for i,z in sectors.items():out[i]=z
   report.append(info)
 # Full-file exact control comparison. All non-video sectors and PSMF header unchanged.
 assert out[0]==a[0];audio=0;nativepes=0
 for j,(x,y,z) in enumerate(zip(a[1:],b[1:],out[1:]),1):
  assert x[:14]==y[:14]==z[:14];assert list(parse(x))==list(parse(z)),(name,j)
  for q,t,nn in parse(x):
   if t==224:
    nativepes+=1;assert x[q:q+9]==z[q:q+9]
    if x[q+7]&0x80:
     k=q+(19 if x[q+7]&0x40 else 14);assert x[k:q+9+x[q+8]]==z[k:q+9+z[q+8]]
    else:assert x[q:q+9+x[q+8]]==z[q:q+9+z[q+8]]
   elif t==191:assert x[q:q+6+18]==z[q:q+6+18]
   else:assert x[q:q+6+nn]==z[q:q+6+nn]
  if any(t==189 for _,t,_ in parse(x)):assert x==y==z;audio+=1
 ng,nn=getgroups(out);assert nn==n and all([(i,q) for i,q,t in anchor(a,g)]==[(i,q) for i,q,t in anchor(out,k)] for g,k in zip(ag,ng));final=b''.join(out);assert len(final)==len(src)
 return final,{'sha_original':sha(src),'sha_before':sha(prev),'sha_after':sha(final),'frames':n,'gops':len(ag),'gops_repaired':len(targets),'audio_sectors_unchanged':audio,'video_pes_native':nativepes,'modes':dict(collections.Counter(v['mode'] for v in report)),'groups':report,'psmf_header_and_scr_exact':True,'all_packet_layouts_native':True,'all_pts_anchor_packet_positions_exact':True,'pts_anchor_values_changed':sum(v['pts_anchor_changes'] for v in report),'max_pts_anchor_shift_frames':max((v['max_pts_anchor_shift_frames'] for v in report),default=0)}
def main():
 report={}
 with open(R.parent/'JP.iso','rb') as f,open(R.parent/'A09AO.iso','rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as n:
  assert sha(m)==JP and sha(n)==AO
  for k,(p,z) in iso_files(m).items():
   if not k.endswith('.PMF'):continue
   name=k.rsplit('/',1)[1];final,q=repair(name,m[p:p+z],n[p:p+z]);(R/('AP_'+name)).write_bytes(final);report[name]=q;(R/'repair_report.json').write_text(json.dumps(report,indent=2)+'\n');print('DONE',name,q['modes'],flush=True)
if __name__=='__main__':main()
