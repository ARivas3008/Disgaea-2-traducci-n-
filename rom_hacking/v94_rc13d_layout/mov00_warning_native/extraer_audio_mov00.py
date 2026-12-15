#!/usr/bin/env python3
"""Extract exact ATRAC3plus frames from the locally owned MOV00.PMF, decode
them, and create a private time-aligned MP4 reference. Does not modify PMF.
Usage: python extraer_audio_mov00.py MOV00_ES.pmf directory
Requires FFmpeg and adjacent reconstruir_mov00.py.
"""
import struct,uuid,subprocess,sys
from pathlib import Path
from reconstruir_mov00 import pes,sha,need,DEST,SRC
def pts(x):
    return ((x[0]>>1&7)<<30)|(x[1]<<22)|((x[2]>>1)<<15)|(x[3]<<7)|(x[4]>>1)
def main(src,out):
    b=src.read_bytes();need(sha(b) in (SRC,DEST),'unrecognized PMF')
    out.mkdir(parents=True,exist_ok=True)
    packets=[(p,e) for k,p,e in pes(b) if k==0xbd]
    need(len(packets)==886,'audio PES count')
    first=packets[0][0];audio_pts=pts(b[first+9:first+14]);need(audio_pts==85069,'audio PTS')
    audio=b''.join(b[p+9+b[p+8]+4:e] for p,e in packets)
    need(len(audio)==2374*752 and sha(audio)=='9875764a09e960e0d86bfeb7bda8b3a05b12505c023545009729de29add8355a','audio stream hash/size')
    frames=[audio[i:i+752] for i in range(0,len(audio),752)]
    need(all(f[:8]==bytes.fromhex('0fd0285c00000000') for f in frames),'ATRAC header')
    payload=b''.join(f[8:] for f in frames)
    need(sha(payload)=='8f2889b176cf56d35dc4fe62b200b7ab486eba23192366ff77b7ab0e5ba9817e','ATRAC payload')
    fmt=struct.pack('<HHIIHHHHI',0xfffe,2,44100,round(744*44100/2048),744,0,22,2048,3)+uuid.UUID('e923aabf-cb58-4471-a119-fffa01e4ce62').bytes_le
    wave=b'RIFF'+struct.pack('<I',4+8+len(fmt)+8+len(payload))+b'WAVEfmt '+struct.pack('<I',len(fmt))+fmt+b'data'+struct.pack('<I',len(payload))+payload
    atrac=out/'MOV00_audio_atrac.wav';pcm=out/'MOV00_audio_pcm.wav';mp4=out/'MOV00_referencia_sincronizacion.mp4'
    need(not any(p.exists() for p in (atrac,pcm,mp4)),'choose empty output directory')
    atrac.write_bytes(wave)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(atrac),'-c:a','pcm_s16le',str(pcm)],check=True)
    # Original video first PTS=90000; audio first PTS=85069; audio leads by 54.789ms.
    trim=round((90000-audio_pts)*44100/90000)
    subprocess.run(['ffmpeg','-v','error','-i',str(src),'-i',str(pcm),'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f'atrim=start_sample={trim},asetpts=PTS-STARTPTS','-c:a','aac','-b:a','160k','-t','110.11','-movflags','+faststart',str(mp4)],check=True)
    print('Extracted 2374 ATRAC3plus frames; aligned reference:',mp4)
if __name__=='__main__':
    need(len(sys.argv)==3,'usage: input.pmf output_directory')
    main(*map(Path,sys.argv[1:]))
