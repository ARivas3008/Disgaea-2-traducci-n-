#!/usr/bin/env python3
"""RC06: approved scoped editorial correction and fixed-slot audit.
Builds only six diagnostic groups, refuses to enlarge the native pack.
The RC05 beta-02 ISO is a pinned local prerequisite, never distributed.
"""
import argparse,hashlib,json,struct,sys,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v94_rc05'))
import persistent_layout as p
def need(ok,msg):
    if not ok:raise ValueError(msg)
def pinned(path,blob):
    b=path.read_bytes()
    need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob,'Source blob mismatch')
    return json.loads(b)
def file_sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build(pack,fnt,ftd):
    overlay=json.loads((HERE/'EDITORIAL_OVERRIDE.json').read_text())
    plan=pinned(HERE.parent/'v92_p05_event101/EVENT101_PLAN.json',overlay['event_plan_blob'])
    master=pinned(HERE.parents[1]/'script/master/GAME_SCRIPT_MASTER.json',overlay['base_master_blob'])
    entry=next(r for s in master['narrative']['sections'] if s['id']=='CMP02' for r in s['entries'] if r[:4]==['101','talk01_jp.dat','920','0x29CEB'])
    turns=lambda t:[s.split('\n')[1:] for s in t.strip().split('\n\n')]
    jp,es=turns(entry[6]),turns(entry[7])
    need(len(jp)==len(es)==22 and len(plan['groups'])==35,'Wrong editorial inventory')
    for i in range(22):
        gs=[g for g in plan['groups'] if g['turn']==i]
        need([l for g in gs for l in g['jp']]==jp[i] and ' '.join(g['es'] for g in gs)==' '.join(es[i]),'Master mismatch')
    change=overlay['changes'][0]
    need(len(overlay['changes'])==1 and change['group_offset']==85 and change['old_es']=='—Oye, ¿de verdad vas a hacerlo?' and change['new_es']=='Oye, ¿de verdad vas a hacerlo?','Unexpected override')
    need(p.sha(pack)=='9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812','Wrong original pack')
    o,z=struct.unpack_from('<II',pack,1500);talk=pack[o:o+z]
    n=struct.unpack_from('<I',talk)[0];base=8+32*n
    off=lambda i:base+struct.unpack_from('<I',talk,8+32*i)[0]
    old=talk[off(920):off(921)]
    advance,encode=p.font_codec(fnt,ftd)
    groups=[];growth=pages=0
    for g in plan['groups']:
        s=g['offset'];orig=b''.join(b'\x01'+l.encode('cp932')+b'\0' for l in g['jp']);e=s+len(orig)
        need(old[s:e]==orig and old[e]==g['terminal'],'Original group mismatch')
        text=g['es']
        if s==85:
            need(text==change['old_es'] and g['jp']==[change['original_jp']],'Wrong correction source')
            text=change['new_es']
        pg=p.paginate(text,340,101,advance,encode)
        need(g['terminal'] in (2,3) or len(pg)==1,'Unsafe continuation')
        payload=b'\x02'.join(b''.join(b'\x01'+encode(l)+b'\0' for l in page) for page in pg)
        growth+=len(payload)-len(orig);pages+=len(pg)
        groups.append((s,e,g['terminal'],text))
    saved=p.GROUPS
    try:
        p.GROUPS=groups[:6]
        out,qa=p.build(pack,fnt,ftd,340,101)
    finally:p.GROUPS=saved
    need(p.sha(out)=='61bbd4317ca63d632251bdd2bb6bb73220fb87cf9b15912f7e68c8396203a5e7','RC06 output mismatch')
    qa['full_event']={'groups':35,'pages':pages,'growth':growth,'overflow_after_aliases':growth-619}
    need((pages,growth)==(35,2642),'Unexpected full-event audit')
    return out,qa
def main():
    a=argparse.ArgumentParser(description=__doc__)
    for name in ('pack','fnt','ftd','rc05_iso','output'):a.add_argument(name,type=Path)
    a.add_argument('--diagnostic',action='store_true',required=True);x=a.parse_args()
    need(not x.output.exists(),'Output already exists')
    need(file_sha(x.rc05_iso)=='10bf646b0a8480d8be5584bf1841442c7562edcae95290d2430bd52ebf4732b4','Wrong RC05 beta ISO')
    out,qa=build(x.pack.read_bytes(),x.fnt.read_bytes(),x.ftd.read_bytes())
    try:
        shutil.copyfile(x.rc05_iso,x.output)
        with x.output.open('r+b') as f:f.seek(508264448);f.write(out)
        need(file_sha(x.output)=='d980b2b77e2a655395c7b3f7ad3d6551458628c3e820ceed28e5c275682d3de9','ISO hash mismatch')
    except BaseException:
        x.output.unlink(missing_ok=True);raise
    print(json.dumps(qa,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
