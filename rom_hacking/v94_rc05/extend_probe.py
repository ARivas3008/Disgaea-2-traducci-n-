#!/usr/bin/env python3
"""Expand RC05 fixed-size 340px diagnostic from 3 to 6 groups."""
import argparse,hashlib,json,struct
from pathlib import Path
import persistent_layout as p
HERE=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok:raise ValueError(msg)
def build(pack,fnt,ftd):
    raw=(HERE.parent/'v92_p05_event101/EVENT101_PLAN.json').read_bytes()
    need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='7f701d7b97b9bde0630e3bd44d7778bb98e424f1','Wrong approved plan')
    plan=json.loads(raw);need(plan['master_blob']=='95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45','Wrong master')
    need(p.sha(pack)=='9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812','Wrong pack')
    o,z=struct.unpack_from('<II',pack,1500)
    talk=pack[o:o+z];n=struct.unpack_from('<I',talk)[0];base=8+32*n
    s=base+struct.unpack_from('<I',talk,8+32*920)[0]
    e=base+struct.unpack_from('<I',talk,8+32*921)[0]
    old=talk[s:e];groups=[]
    for g in plan['groups'][:6]:
        orig=b''.join(b'\x01'+line.encode('cp932')+b'\0' for line in g['jp'])
        start=g['offset'];end=start+len(orig)
        need(old[start:end]==orig and old[end]==g['terminal'],'Native text/control mismatch')
        groups.append((start,end,g['terminal'],g['es']))
    saved=p.GROUPS
    try:
        p.GROUPS=groups
        out,qa=p.build(pack,fnt,ftd,340,101)
    finally:p.GROUPS=saved
    need(p.sha(out)=='3fb32f3506cf53ad5fd90cebe152158a87e52cd687cfe35c2a4e8755efe5726d','Extended pack mismatch')
    return out,qa
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('pack','fnt','ftd','output'):ap.add_argument(name,type=Path)
    ap.add_argument('--diagnostic',action='store_true',required=True)
    a=ap.parse_args();out,qa=build(a.pack.read_bytes(),a.fnt.read_bytes(),a.ftd.read_bytes())
    with a.output.open('xb') as f:f.write(out)
    print(json.dumps(qa,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
