#!/usr/bin/env python3
"""Apply exact recovered V92-P06-B record replacements to original SCRIPTPACK.DAT.
No full game assets included. Use the verified original, never another patch.
Reverse mode validates patched output and restores records from the original.
"""
import argparse,base64,hashlib,json,struct
from pathlib import Path
def req(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def u32(b,p=0):return struct.unpack_from('<I',b,p)[0]
def rows(b):
    req(b[:8]==b'NISPACK\0','Not NISPACK')
    return [(16+44*i,b[16+44*i:48+44*i].split(b'\0')[0].decode('ascii'),*struct.unpack_from('<III',b,48+44*i)) for i in range(u32(b,12))]
def unpack(b):return {nm:b[o:o+z] for t,nm,o,z,aux in rows(b)}
def record(b,i):
    n=u32(b);base=8+32*n
    req(n==u32(b,4) and 0<=i<n,'Invalid TALK')
    h=struct.unpack_from('<III10H',b,8+32*i)
    o=base+h[0];end=base+u32(b,8+32*(i+1)) if i+1<n else len(b)
    req(base<=o<=end<=len(b),'Record bounds')
    return h,b[o:end]
def talk(b,ch):
    n=u32(b);base=8+32*n;head=bytearray(b[:base]);body=bytearray(b[base:base+u32(b,8)])
    for i in range(n):
        h,old=record(b,i);struct.pack_into('<I',head,8+32*i,len(body));body.extend(ch.get(i,old))
    out=bytes(head+body)
    for i in range(n):
        h,x=record(b,i);hh,y=record(out,i)
        req(h[1:]==hh[1:] and y==ch.get(i,x),'TALK QA')
    return out
def pack(b,ch):
    rr=rows(b);out=bytearray(b[:rr[0][2]])
    for i,(t,nm,o,z,aux) in enumerate(rr):
        if i:out.extend(b'\0'*(-len(out)%2048))
        d=ch.get(nm,b[o:o+z]);struct.pack_into('<II',out,t+32,len(out),len(d));out.extend(d)
    out=bytes(out)
    req(unpack(out)=={**unpack(b),**ch},'NISPACK QA')
    return out
def apply(original,manifest):
    req(sha(original)==manifest['source_sha256'],'Original mismatch')
    req(manifest['format']=='D2-TALK-EVENT-BODY-DELTA-1','Format')
    lookup={}
    for event,oldhash,b64,count in manifest['records']:
        k=(event,oldhash);req(k not in lookup,'Duplicate delta')
        lookup[k]=(base64.b64decode(b64,validate=True),count)
    req(len(lookup)==38,'Unique groups')
    members=unpack(original);ch={};counts={}
    for n,b in members.items():
        if not (n.startswith('talk') and n.endswith('_jp.dat')):continue
        for i in range(u32(b)):
            h,old=record(b,i);k=(h[1],sha(old))
            if k not in lookup:continue
            ch.setdefault(n,{})[i]=lookup[k][0];counts[k]=counts.get(k,0)+1
    req(counts=={k:v[1] for k,v in lookup.items()},'Copy counts')
    req(sum(map(len,ch.values()))==425 and len(ch)==17,'Coverage mismatch')
    patched=pack(original,{n:talk(members[n],c) for n,c in ch.items()})
    req(sha(patched)==manifest['target_sha256'],'Target mismatch')
    pm=unpack(patched)
    restored=pack(patched,{n:talk(pm[n],{i:record(members[n],i)[1] for i in c}) for n,c in ch.items()})
    req(restored==original,'Reverse mismatch')
    return patched
def main():
    p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('output',type=Path);p.add_argument('--manifest',type=Path,default=Path(__file__).with_name('RECOVERED_NATIVE_DELTA.json'));p.add_argument('--reverse',type=Path,help='verified patched SCRIPTPACK to reverse using original')
    a=p.parse_args();orig=a.original.read_bytes();m=json.loads(a.manifest.read_text(encoding='utf-8'));patched=apply(orig,m)
    if a.reverse:req(a.reverse.read_bytes()==patched,'Patched input mismatch')
    with a.output.open('xb') as f:f.write(orig if a.reverse else patched)
    print(sha(orig if a.reverse else patched))
if __name__=='__main__':main()
