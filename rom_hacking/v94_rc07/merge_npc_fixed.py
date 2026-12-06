#!/usr/bin/env python3
"""RC07: merge 20 recovered P06 dialogue keys with the full ritual.
Every physical copy is admitted atomically, only within original member slots.
No global allocation or all-context runtime certification is implied.
"""
import argparse,collections,json,re,struct,shutil
from pathlib import Path
import compact_event101 as c
HERE=Path(__file__).resolve().parent
PREFIX=re.compile(rb'\x07\x02\x00\x05..'+bytes.fromhex('04ffff0000000effff00000018ffff00000008ffff00'),re.S)
SUFFIX={bytes.fromhex('03ff'),bytes.fromhex('03ff0b000000')}
TARGET_PACK='e936f541cb6115864c32dbec07ab329e308c77beee52be08258265f3cb85c71b'
TARGET_ISO='5ca0a87a34755df03a14744f036d595ca946e52fa600b12c5627c46b564021be'
def fnv(s):
    h=2166136261
    for ch in s:h=((h^ord(ch))*16777619)&0xffffffff
    return f'{h:08x}'
def one_turn(text):
    paras=text.strip().split('\n\n');c.need(len(paras)==1,'Multiple turns')
    first,*rest=paras[0].splitlines()
    m=re.fullmatch(r'([^:：]+)[:：]\s*(.*)',first);c.need(m is not None,'Speaker boundary')
    return ([m[2]] if m[2] else [])+rest
def build(pack,compact,fnt,ftd):
    c.need(c.sha(pack)==c.SOURCE_PACK and c.sha(compact)==c.TARGET_PACK,'Wrong originals or compact event')
    doc=json.loads((HERE/'NPC_CANDIDATES.json').read_text())
    master=c.pinned(HERE.parents[1]/'script/master/GAME_SCRIPT_MASTER.json','95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45')
    plan=c.pinned(HERE.parent/'v92_p06/PLAN.json','32f192325f3b0ac5173f8173d4f49cc55899bb25')
    c.need(doc['master_blob']==plan['master_blob']=='95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45' and doc['source_plan_blob']=='32f192325f3b0ac5173f8173d4f49cc55899bb25','Source pins')
    lookup={(s['id'],r[1],int(r[2]),int(r[0]),r[3]):r for s in master['narrative']['sections'] for r in s['entries']}
    historical={(r['section'],r['resource'],r['record'],r['event'],r['offset']):r for r in plan['entries']}
    advance,encode=c.p.font_codec(fnt,ftd)
    members={};copies=collections.defaultdict(list);recs={};changes=collections.defaultdict(dict);room={};headers={}
    for i in range(struct.unpack_from('<I',pack,12)[0]):
        h=16+44*i;o,z=struct.unpack_from('<II',pack,h+32);name=pack[h:h+32].split(b'\0')[0].decode()
        if not re.fullmatch(r'talk\d+_jp\.dat',name):continue
        t=pack[o:o+z];n,b,offs,rs=c.read_talk(t);members[name]=t;headers[name]=(h,o,z);room[name]=0
        for j,r in enumerate(rs):
            ev=struct.unpack_from('<I',t,8+32*j+4)[0];recs[name,j]=(ev,offs[j],r);copies[ev,r].append((name,j))
    name='talk01_jp.dat';h,o,z=headers[name]
    ct=compact[o:o+struct.unpack_from('<I',compact,h+36)[0]]
    _,_,_,cr=c.read_talk(ct);changes[name][920]=cr[920];room[name]=z-len(ct)
    report=[];candidates=[]
    for section,i,ev,off,jh,eh,jp,es in doc['rows']:
        key=(section,name,i,ev,off);hist=historical[key];e=lookup[key]
        c.need(hist['jp_fnv1a']==jh==fnv('\n'.join(jp)) and hist['es_fnv1a']==eh==fnv(es),'Historical fingerprint')
        c.need(one_turn(e[6])==jp and ' '.join(one_turn(e[7]))==es,'Editorial source')
        ev0,o0,old=recs[name,i];c.need((ev0,o0)==(ev,int(off,16)),'Native key')
        src=b''.join(b'\x01'+l.encode('cp932')+b'\0' for l in jp);c.need(old.count(src)==1,'Ambiguous source')
        pos=old.index(src);end=pos+len(src);c.need(PREFIX.fullmatch(old[:pos]) and old[end:] in SUFFIX,'Native shape')
        dst,pages=c.payload(es,advance,encode,3);new=old[:pos]+dst+old[end:]
        c.need(new[:pos]+src+new[pos+len(dst):]==old,'Reverse delta')
        cp=copies[ev,old];d=len(new)-len(old);candidates.append((d,section,i,ev,off,new,cp,pages))
    c.need(len(candidates)==31,'Candidate inventory')
    for d,section,i,ev,off,new,cp,pages in sorted(candidates,key=lambda x:(x[0],x[2])):
        counts=collections.Counter(n for n,j in cp);fit=all(room[n]-d*k>=0 for n,k in counts.items())
        if fit:
            for n,j in cp:
                c.need(j not in changes[n],'Duplicate physical record');changes[n][j]=new
            for n,k in counts.items():room[n]-=d*k
        report.append(dict(section=section,record=i,event=ev,offset=off,delta=d,copies=len(cp),status='inserted' if fit else 'capacity_blocked',pages=pages))
    out=bytearray(pack);mqa=[]
    for n,ch in changes.items():
        if not ch:continue
        t=members[n];h,o,z=headers[n];nt=c.fixed_member(t,ch,[254,255,884,887] if n==name else [],z)
        c.need(z-len(nt)==room[n],'Slot calculation')
        struct.pack_into('<I',out,h+36,len(nt));out[o:o+z]=nt+bytes(z-len(nt))
        mqa.append(dict(resource=n,records=len(ch),original_size=z,size=len(nt),slack=z-len(nt)))
    accepted=sum(r['status']=='inserted' for r in report);physical=sum(r['copies'] for r in report if r['status']=='inserted')
    c.need((accepted,physical,len(mqa))==(20,260,13) and len(out)==len(pack) and c.sha(out)==TARGET_PACK,'Exact batch result mismatch')
    return bytes(out),dict(pack_sha256=c.sha(out),candidates=len(candidates),accepted=accepted,physical_npc_records=physical,members=mqa,entries=report,ritual_groups=35,release_allowed=False)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ('original_pack','compact_pack','fnt','ftd','compact_iso','output'):ap.add_argument(n,type=Path)
    ap.add_argument('--diagnostic',action='store_true',required=True);a=ap.parse_args()
    c.need(not a.output.exists() and c.file_sha(a.compact_iso)==c.TARGET_ISO,'Output or source ISO')
    out,qa=build(a.original_pack.read_bytes(),a.compact_pack.read_bytes(),a.fnt.read_bytes(),a.ftd.read_bytes())
    try:
        shutil.copyfile(a.compact_iso,a.output)
        with a.output.open('r+b') as f:f.seek(508264448);f.write(out)
        c.need(c.file_sha(a.output)==TARGET_ISO,'Exact output ISO')
    except BaseException:
        a.output.unlink(missing_ok=True);raise
    print(json.dumps(qa,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
