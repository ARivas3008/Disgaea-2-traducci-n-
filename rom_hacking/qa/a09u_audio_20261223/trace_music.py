"""Normalize privately captured PPSSPP logs; no audio, game binaries or images in output.
Usage: python trace_music.py JP/stdout T/stdout DLC_AUDIO/stdout
Each log is produced on the user's local installation using the logpoints listed below.
"""
import collections, hashlib, json, re, sys
from pathlib import Path
LOGPOINTS={"PLAY":0x088276a4,"STOP":0x08827b9c,"SET_STREAM":0x0882638c,"FADE":0x08827af4,"FADE_START":0x088278f8,"STOP_OLD":0x08826444,"STOP_CONFIRMED":0x08826470}
def analyze(path):
    data=Path(path).read_bytes();log=data.decode(errors='replace')
    events=[]
    for m in re.finditer(r'BKP PC=([0-9a-f]+): (\w+) a0=([0-9a-f]+) a1=([0-9a-f]+) a2=([0-9a-f]+) a3=([0-9a-f]+) ra=([0-9a-f]+)',log):
        pc,label,*r=m.groups();a0,a1,a2,a3,ra=map(lambda x:int(x,16),r)
        event={'event':label,'pc':pc,'caller':f'{ra:08x}'}
        if label in ('PLAY','FADE_START'):event['track_id']=a1
        if label=='SET_STREAM':event.update(channel=a0,bank_offset=a2,stream_bytes=a3)
        if label=='FADE':event.update(enabled=a1,duration=a2)
        events.append(event)
    def counts(p):return dict(collections.Counter(re.findall(p,log)))
    return {'log_sha256':hashlib.sha256(data).hexdigest(),'host_secondary_instance_muted':'silencing audio' in log,'atrac_decode_ids':counts(r'sceAtracDecodeData\((\d+),'),'atrac_buffer_start_ids':counts(r'sceAtracSetHalfwayBuffer\((\d+),'),'events':events}
if __name__=='__main__':
    print(json.dumps({Path(x).parent.name:analyze(x) for x in sys.argv[1:]},indent=2))
