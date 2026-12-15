#!/usr/bin/env python3
"""Reconstruct the approved MOV00 warning in a private PSMF staging copy.
Usage: python reconstruir_mov00.py original.pmf approved_v2.mp4 output.pmf
Requires FFmpeg/FFprobe, libx264, NumPy. No distributed ISO or game assets.
"""
import hashlib,json,re,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
SRC='e0abe4bb6f8070268dd89eed2a86d2efd171f751db60e936b9731e6a93183752'
PREVIEW='0880874b6458c81791ec1bd2cf65bd035b2f83f4768b0f489f0909580f8a3c19'
DEST='e79f03347860ff2ac5049bcfc1be9b9e6dfe6f9435a8fde565ef76a4b981d82c'
N=177; FS=195840

def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def run(*args):subprocess.run(args,check=True)
def decode(path,out,limit=None):
    run('ffmpeg','-v','error','-y','-i',str(path),*(['-frames:v',str(limit)] if limit else []),'-pix_fmt','yuv420p','-f','rawvideo',str(out))
def encode(path,out):
    run('ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','480x272','-r','30000/1001','-i',str(path),'-c:v','libx264','-profile:v','main','-level','2.1','-preset','veryslow','-qp','34','-x264-params','keyint=59:min-keyint=59:scenecut=0:bframes=0:ref=1:aud=1:repeat-headers=1:weightp=0:threads=1:lookahead-threads=1:8x8dct=0','-color_primaries','smpte170m','-color_trc','smpte170m','-colorspace','smpte170m','-f','h264',str(out))
def pes(b):
    need(b[:8]==b'PSMF0015' and int.from_bytes(b[8:12],'big')==2048 and len(b)%2048==0,'PSMF')
    need(int.from_bytes(b[12:16],'big')==len(b)-2048,'PSMF stream length')
    for so in range(2048,len(b),2048):
        need(b[so:so+4]==b'\0\0\1\xba','pack')
        p=so+14+(b[so+13]&7)
        while p<so+2048:
            need(b[p:p+3]==b'\0\0\1','PES start');k=b[p+3];e=p+6+int.from_bytes(b[p+4:p+6],'big');need(e<=so+2048,'PES bounds')
            yield k,p,e
            p=e
        need(p==so+2048,'sector length')
def access_units(enc):
    ms=list(re.finditer(b'\x00\x00\x00?\x01',enc));f=[]
    for i,m in enumerate(ms):
        n=enc[m.end()]&31;seg=enc[m.start():ms[i+1].start() if i+1<len(ms) else len(enc)]
        if n==9:f.append(bytearray())
        if n!=6:f[-1]+=seg
    return f

def reconstruct(src,preview,out):
    b=src.read_bytes();need(sha(b)==SRC,'source hash');need(sha(preview.read_bytes())==PREVIEW,'approved preview hash')
    p=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts,size,pos,flags','-of','json',str(src)]))['packets'];need(len(p)==3300,'AU count')
    need([i for i,x in enumerate(p[:178]) if 'K'in x['flags']]==[0,59,118,177],'GOP map')
    sizes=[int(x['size']) for x in p[:N]];cut=sum(sizes);need(cut==343598,'budget')
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);decode(src,d/'orig',N);decode(preview,d/'approved')
        a=np.fromfile(d/'orig',np.uint8).reshape(-1,FS);v=np.fromfile(d/'approved',np.uint8).reshape(-1,FS);need(a.shape[0]==177 and v.shape[0]==174,'frames')
        c=a.copy();c[:167]=v[:167];c[0]=a[0]
        for i in range(1,167):
            if i not in (59,118) and sizes[i]<600:c[i]=c[i-1]
        for i in range(167,177):c[i]=c[i-1]
        c.tofile(d/'raw');encode(d/'raw',d/'pass1');decode(d/'pass1',d/'decoded')
        r=np.fromfile(d/'decoded',np.uint8).reshape(-1,FS);c[165:]=r[164];c.tofile(d/'raw');encode(d/'raw',d/'pass2');f=access_units((d/'pass2').read_bytes())
    need(len(f)==N,'encoded AU count');new=bytearray()
    for au,n in zip(f,sizes):
        gap=n-len(au);need(gap==0 or gap>=6,'AU exceeds budget');new+=au
        if gap:new+=b'\0\0\0\1\x0c'+b'\xff'*(gap-6)+b'\x80'
    need(len(new)==cut,'total budget');positions=[];es=bytearray()
    for k,p,e in pes(b):
        if k==0xe0:
            x=p+9+b[p+8];need(x<=e,'PES header');positions.append((x,e));es+=b[x:e]
    need(es[cut:cut+6]==b'\0\0\0\1\x09\x10' and b'\0\0\0\1\x27' in es[cut:cut+100],'splice IDR')
    result=bytearray(b);at=0
    for x,e in positions:
        n=min(e-x,cut-at)
        if n<=0:break
        result[x:x+n]=new[at:at+n];at+=n
    need(at==cut and len(result)==len(b),'stream length');need(sha(result)==DEST,'target hash; check FFmpeg/x264 versions')
    need(all(b[p:e]==result[p:e] for k,p,e in pes(b) if k!=0xe0),'non-video PES')
    out.write_bytes(result);print('PMF verified:',sha(result))

if __name__=='__main__':
    need(len(sys.argv)==4,'usage: original.pmf approved_v2.mp4 output.pmf');reconstruct(*map(Path,sys.argv[1:]))
