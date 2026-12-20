#!/usr/bin/env python3
"""Prepare selectively edited native video frames from already supplied files."""
from pathlib import Path
import numpy as np,subprocess
from PIL import Image
from fix_psp_logos import logo
P=Path(__file__).resolve().parent
def run(cmd,**kwargs):return subprocess.run(cmd,check=True,**kwargs)
def prepare(name,srcpath,frames_total,groups,w,h):
 fs=w*h*3//2;raw=P/f'{name}.raw'
 run(['ffmpeg','-nostdin','-v','error','-threads','3','-i',str(srcpath),'-map','0:v:0','-an','-pix_fmt','yuv420p','-vsync','0','-f','rawvideo','-y',str(raw)])
 first,last=(785,1020) if name=='MOV00' else (332,434)
 a=run(['ffmpeg','-nostdin','-v','error','-threads','3','-i',str(srcpath),'-vf',f'trim=start_frame={first}:end_frame={last}','-an','-pix_fmt','rgb24','-vsync','0','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE).stdout
 a=np.frombuffer(a,dtype=np.uint8).reshape(-1,h,w,3);out=a.copy()
 native=logo();native=native.crop(native.getbbox())
 if name=='MOV00':
  # The moon and sky are stationary during this title shot; retain native Japanese clean plate and all frames outside 825..994.
  clean=a[820-first];overlay=native.resize((321,117),Image.Resampling.LANCZOS)
  mask=np.zeros((h,w),dtype=np.float32);mask[59:217,72:408]=1
  for f in range(825,995):
   t=(min(1,(f-824)/26))
   base=(a[f-first]*(1-mask[:,:,None])+clean*mask[:,:,None]).astype('uint8')
   im=Image.fromarray(base).convert('RGBA');z=overlay.copy();z.putalpha(z.getchannel('A').point(lambda v:round(v*t)));im.alpha_composite(z,(80,72));out[f-first]=np.asarray(im.convert('RGB'))
  start,stop=825,995
 else:
  overlay=native.resize((136,50),Image.Resampling.LANCZOS)
  ref=a[420-first].astype('float32')
  for f in range(380,434):
   # Intro crossfade: cancel contribution of old title while retaining outgoing image.
   t=max(0,min(1,(f-380)/28))
   if f>=431:t=(434-f)/4
   # During full logo and fade-out, clean original black (no residual old subtitle).
   base=np.clip(a[f-first].astype('float32')-ref*t,0,255).astype('uint8') if f<387 else np.zeros((h,w,3),dtype='uint8')
   im=Image.fromarray(base).convert('RGBA');z=overlay.copy();z.putalpha(z.getchannel('A').point(lambda v:round(v*t)));im.alpha_composite(z,(4,13));out[f-first]=np.asarray(im.convert('RGB'))
  start,stop=380,434
 # Only rewrite affected native frames in raw input; frames outside edits retain decoded YUV exactly.
 modified=run(['ffmpeg','-nostdin','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate','30000/1001','-i','pipe:0','-pix_fmt','yuv420p','-f','rawvideo','pipe:1'],input=out[start-first:stop-first].tobytes(),stdout=subprocess.PIPE).stdout
 assert len(modified)==(stop-start)*fs
 with raw.open('r+b') as f:f.seek(start*fs);f.write(modified)
 sample=900 if name=='MOV00' else 420;Image.fromarray(out[sample-first]).save(P/f'private_{name}_new.png')
 target=[g for g in groups if g['frame']<stop and g['frame']+g['n']>start]
 return target,raw,dict(first_frame=start,last_frame=stop-1,native_title=True)
