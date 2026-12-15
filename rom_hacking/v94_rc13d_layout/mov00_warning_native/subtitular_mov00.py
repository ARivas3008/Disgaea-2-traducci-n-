#!/usr/bin/env python3
"""Burn a supplied UTF-8 SRT into approved MOV00 PSMF, preserving PES and size.
Strict proof-of-concept: fail closed if any GOP cannot fit original AU budgets.
Requires adjacent reconstruir_mov00.py, FFmpeg/libx264, Pillow, NumPy.
Times are relative to first decoded video frame, not MPEG-PS PTS origin.
"""
import argparse, hashlib, json, re, subprocess, tempfile
from pathlib import Path
from fractions import Fraction
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from reconstruir_mov00 import pes, access_units, need, sha, DEST
W,H=480,272
FPS=Fraction(30000,1001)
FS=W*H*3//2

def timestamp(s):
    h,m,sec,ms=map(int,re.split('[:,.]',s));need(m<60 and sec<60 and ms<1000,'timestamp')
    return Fraction(h*3600000+m*60000+sec*1000+ms,1000)

def parse_srt(path):
    cues=[]
    for block in re.split(r'\n\s*\n',path.read_text(encoding='utf-8-sig').strip()):
        lines=block.splitlines();need(len(lines)>=3 and lines[0].isdigit(),'SRT block')
        m=re.fullmatch(r'(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,.]\d{3})',lines[1]);need(m,'SRT time')
        a,b=map(timestamp,m.groups());need(Fraction(177,1)/FPS<=a<b<=Fraction(3300,1)/FPS,'cue outside song interval or overlaps approved warning')
        need(1<=len(lines[2:])<=2 and all(x.strip() for x in lines[2:]),'one or two plain text lines required')
        need(not cues or a>=cues[-1][1],'overlapping or unordered cues');cues.append((a,b,lines[2:]))
    need(cues,'empty SRT');return cues

def masks(lines,font):
    s=3; im=Image.new('L',(W*s,H*s)); out=im.copy()
    d=ImageDraw.Draw(im);e=ImageDraw.Draw(out)
    for i,t in enumerate(lines):
        x=W*s//2;y=(H-16-(len(lines)-1-i)*21)*s
        need(d.textlength(t,font=font)<=448*s,'subtitle too wide at native resolution: '+t)
        d.text((x,y),t,font=font,fill=255,anchor='ms')
        e.text((x,y),t,font=font,fill=255,stroke_width=2*s,stroke_fill=255,anchor='ms')
    return [np.asarray(v.resize((W,H),Image.Resampling.LANCZOS),np.float32)/255 for v in (out,im)]

def burn(f,m):
    outline,fill=m; y=f[:W*H].reshape(H,W); y[:]=np.clip(np.round((y*(1-outline)+16*outline)*(1-fill)+235*fill),0,255)
    for ch in f[W*H:].reshape(2,H//2,W//2):
        a=outline.reshape(H//2,2,W//2,2).mean((1,3)); ch[:]=np.round(ch*(1-a)+128*a)

def packets(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=size,flags','-of','json',str(path)]))['packets']

def encode(raw,n,sizes,d):
    for qp in (24,30,34,38,42,46,50,51):
        p=d/'gop.h264';subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','480x272','-r','30000/1001','-i',str(raw),'-c:v','libx264','-profile:v','main','-level','2.1','-preset','veryslow','-qp',str(qp),'-x264-params',f'keyint={n}:min-keyint={n}:scenecut=0:bframes=0:ref=1:aud=1:repeat-headers=1:weightp=0:threads=1:lookahead-threads=1:8x8dct=0','-color_primaries','smpte170m','-color_trc','smpte170m','-colorspace','smpte170m','-f','h264',str(p)],check=True)
        au=access_units(p.read_bytes());need(len(au)==n,'AU count')
        gaps=[z-len(x) for x,z in zip(au,sizes)]
        if all(g==0 or g>=6 for g in gaps):
            data=bytearray()
            for x,g in zip(au,gaps):
                data+=x
                if g:data+=b'\0\0\0\1\x0c'+b'\xff'*(g-6)+b'\x80'
            return bytes(data),qp
    raise ValueError('GOP exceeds original per-AU budget; no output published')

def framemd5(path):
    b=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v:0','-f','framemd5','-'])
    return [l.split(b',')[-1].strip() for l in b.splitlines() if l and not l.startswith(b'#')]

def main(src,srt,out,fontpath):
    need(src.resolve()!=out.resolve() and not out.exists(),'output must be new')
    b=src.read_bytes();need(sha(b)==DEST,'approved PMF hash')
    cues=parse_srt(srt);font=ImageFont.truetype(str(fontpath),54)
    styles=[(a,c,masks(t,font)) for a,c,t in cues]
    p=packets(src);need(len(p)==3300,'frame count');sizes=[int(x['size']) for x in p]
    offsets=np.cumsum([0]+sizes);keys=[i for i,x in enumerate(p) if 'K' in x['flags']]+[len(p)]
    need(keys[:4]==[0,59,118,177],'approved GOP map')
    sectors=list(pes(b));positions=[(x+9+b[x+8],e) for k,x,e in sectors if k==224]
    es=bytearray(b''.join(b[x:e] for x,e in positions));need(len(es)==offsets[-1],'video payload length')
    touched=[]
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);raw=d/'all.yuv';subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(src),'-map','0:v:0','-pix_fmt','yuv420p','-f','rawvideo',str(raw)],check=True)
        need(raw.stat().st_size==len(p)*FS,'decoded size');frames=np.memmap(raw,mode='r',dtype=np.uint8,shape=(len(p),FS))
        for a,z in zip(keys,keys[1:]):
            affected=[(i,m) for i in range(a,z) for st,en,m in styles if st<=Fraction(i,1)/FPS<en]
            if not affected:continue
            need(a>=177,'protected warning')
            head=es[offsets[a]:offsets[a]+100];need(head.startswith(b'\0\0\0\1\x09\x10') and b'\0\0\0\1\x27' in head,'GOP independent header')
            f=frames[a:z].copy()
            for i,m in affected:burn(f[i-a],m)
            gp=d/'raw.yuv';f.tofile(gp);v,qp=encode(gp,z-a,sizes[a:z],d)
            need(len(v)==offsets[z]-offsets[a],'budget');es[offsets[a]:offsets[z]]=v;touched.append((a,z,qp,len(affected)))
            print('GOP',touched[-1],flush=True)
        del frames
        need(touched,'no subtitle frames');res=bytearray(b);at=0
        for x,e in positions:res[x:e]=es[at:at+e-x];at+=e-x
        need(at==len(es) and len(res)==len(b),'container size')
        need(all(b[x:e]==res[x:e] for k,x,e in sectors if k!=224),'nonvideo PES changed')
        need(all(b[x:x+9+b[x+8]]==res[x:x+9+b[x+8]] for k,x,e in sectors if k==224),'video PES header changed')
        candidate=d/'verified.pmf';candidate.write_bytes(res);old,new=framemd5(src),framemd5(candidate);need(len(old)==len(new)==3300,'decoded frames')
        changed={i for i,(x,y) in enumerate(zip(old,new)) if x!=y};allowed={i for a,z,_,_ in touched for i in range(a,z)}
        need(changed and changed<=allowed and all(i>=177 for i in changed),'unexpected decoded differences')
        out.write_bytes(res)
        print(json.dumps({'source_sha256':sha(b),'target_sha256':sha(res),'size':len(res),'gops':touched,'decoded_frames':len(new),'changed_frames':len(changed),'unchanged_frames':len(new)-len(changed),'audio_and_nonvideo_pes_identical':True,'warning_frames_identical':True},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('src',type=Path);p.add_argument('srt',type=Path);p.add_argument('out',type=Path);p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'));a=p.parse_args();main(a.src,a.srt,a.out,a.font)
