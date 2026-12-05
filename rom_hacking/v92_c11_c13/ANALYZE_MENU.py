#!/usr/bin/env python3
"""Inspect candidate choices in a single original TALK record body."""
import argparse,json
from pathlib import Path
def analyze(d):
    ss=[]
    for i,x in enumerate(d):
        if x!=1:continue
        j=d.find(b'\0',i+1)
        if j<=i+1 or any(c<32 for c in d[i+1:j]):continue
        try:t=d[i+1:j].decode('cp932')
        except UnicodeError:continue
        if t.startswith(('・','→','←')) and (d[i-1:i]==b'\x14' or d[i-2:i-1]==b'\x14'):ss.append((i,j+1,t))
    out=[]
    for k,(i,j,t) in enumerate(ss):
        end=ss[k+1][0] if k+1<len(ss) else len(d)
        tail=d[j:end]
        out.append({'index':k,'offset':i,'text':t,'action_hex':tail.hex(),'candidate_event':int.from_bytes(tail[1:4],'little') if tail[:1]==b'\x0c' and len(tail)>=4 else None})
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('record',type=Path);a=p.parse_args()
    print(json.dumps(analyze(a.record.read_bytes()),ensure_ascii=False,indent=2))
