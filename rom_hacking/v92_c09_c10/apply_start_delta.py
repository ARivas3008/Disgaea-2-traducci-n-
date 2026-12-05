#!/usr/bin/env python3
"""V92-C09/C10 r03: standalone reversible START / DLC application.
Provide START_DELTAS.json from the r03 downloadable package. No game files included."""
import argparse, hashlib, json, struct
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b,p): return struct.unpack_from('<I',b,p)[0]
def decode(s):
    m=s[12];out=bytearray();i=16
    assert u32(s,8)==len(s)-4
    while i<len(s):
        b=s[i];i+=1
        if b!=m:out.append(b);continue
        d=s[i];i+=1
        if d==m:out.append(m);continue
        l=s[i];i+=1;d-=d>m
        assert 0<d<=len(out) and l>0
        out.extend((out[-d:]*((l+d-1)//d))[:l])
    assert len(out)==u32(s,4)
    return bytes(out)
def packrows(b):
    for i in range(u32(b,12)):
        t=16+44*i;name=b[t:t+32].split(b'\0',1)[0].decode();o,s,aux=struct.unpack_from('<III',b,t+32);yield t,name,o,s,aux
def edat_start(ed):
    for t,n,o,s,aux in packrows(ed):
        if n.lower()=='start_jp.lzs':return ed[o:o+s]
    raise ValueError('no start')
def replace_edat(ed,ss):
    rows=list(packrows(ed));t,n,o,l,aux=next(x for x in rows if x[1].lower()=='start_jp.lzs')
    assert o+l==len(ed)
    out=bytearray(ed[:o]);struct.pack_into('<I',out,t+36,len(ss));out.extend(ss);out=bytes(out)
    assert edat_start(out)==ss
    for tt,nn,oo,ll,aa in rows:
        if nn.lower()!='start_jp.lzs':assert out[oo:oo+ll]==ed[oo:oo+ll]
    return out
def splice(b,spans,reverse=False):
    out=[];p=0
    for s in spans:
        off=s['patched_offset' if reverse else 'original_offset']
        a=bytes.fromhex(s['new_hex' if reverse else 'old_hex'])
        v=bytes.fromhex(s['old_hex' if reverse else 'new_hex'])
        if off<p or b[off:off+len(a)]!=a:raise ValueError('delta mismatch')
        out.extend([b[p:off],v]);p=off+len(a)
    out.append(b[p:]);return b''.join(out)
def run(base,edats,m,reverse=False):
    src,dst=('patched','original') if reverse else ('original','patched')
    def apply(b,row):
        if sha(b)!=row[src+'_sha256']:raise ValueError('unexpected START hash')
        out=splice(b,row['compressed_spans'],reverse)
        if sha(out)!=row[dst+'_sha256']:raise ValueError('unexpected output hash')
        if sha(decode(out))!=row[dst+'_raw_sha256']:raise ValueError('unexpected decoded hash')
        return out
    rows={x[src+'_sha256']:x for x in m['archives']}
    base_row=next(x for x in m['archives'] if x['container']=='base')
    b=apply(base,base_row);cache={};out={}
    expected={r['name']:r for r in m['edats']}
    if set(edats)!=set(expected):raise ValueError('expected exactly 18 Japanese DLC EDAT')
    for name,ed in edats.items():
        r=expected[name]
        if sha(ed)!=r[src+'_sha256']:raise ValueError('EDAT input hash: '+name)
        ss=edat_start(ed);h=sha(ss)
        if h!=r['start_'+src+'_sha256']:raise ValueError('START variant: '+name)
        if h not in cache:cache[h]=apply(ss,rows[h])
        result=replace_edat(ed,cache[h])
        if sha(result)!=r[dst+'_sha256']:raise ValueError('EDAT output hash: '+name)
        out[name]=result
    return b,out
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--start',type=Path,required=True);p.add_argument('--dlc',type=Path,required=True)
    p.add_argument('--manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--reverse',action='store_true')
    a=p.parse_args()
    if a.output.exists():p.error('output must not exist')
    m=json.loads(a.manifest.read_text(encoding='utf8'))
    inputs={r['name']:(a.dlc/r['name']).read_bytes() for r in m['edats']}
    b,out=run(a.start.read_bytes(),inputs,m,a.reverse)
    a.output.mkdir(parents=True);(a.output/'DLC').mkdir()
    (a.output/'START_JP.LZS').write_bytes(b)
    for n,d in out.items():(a.output/'DLC'/n).write_bytes(d)
    print('OK: base START + 5 variants + 18 EDAT; all hashes verified')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Do not run with -O')
    main()
