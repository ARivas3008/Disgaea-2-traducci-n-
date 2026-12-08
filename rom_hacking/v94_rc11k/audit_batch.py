#!/usr/bin/env python3
"""Reproduce RC11K's reviewed base-only narrative audit; no ISO output."""
import argparse, hashlib, json, pathlib, sys
P=pathlib.Path
HERE=P(__file__).resolve().parent
RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11j'))
import audit_dialogues as j
def need(ok,msg):
    if not ok:raise ValueError(msg)
def pinned(path,digest):
    b=path.read_bytes()
    need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==digest,str(path)+' blob mismatch')
    return b
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=P);p.add_argument('report',type=P)
    a=p.parse_args()
    scope=json.loads(pinned(RH/'v94_rc11i/PACK_NATIVE_INDEX.json','bc67d34b958db76e596b2819aebed76382cfac38'))
    old=json.loads(pinned(RH/'v94_rc11j/REVIEWED_CUTS.json','6e2daafbf469953ce7287116056acc77e80d87e6'))
    pinned(RH/'v94_rc11j/audit_dialogues.py','f99647211e2c91f0ece1b7b8d362c07d5a5f7f52')
    raw=pinned(HERE/'RC11K_CUTS.tsv','cb42aac2b79f25178b0341ef924f2d7c00b8367c')
    selected=[x['key'] for x in scope['entries'] if not x['menu_candidate']]
    need(len(selected)==151,'scope')
    serial='\n'.join('|'.join(x['key'])+'|'+str(int(x['menu_candidate'])) for x in sorted(scope['entries'],key=lambda x:x['key']))
    need(hashlib.sha256(serial.encode()).hexdigest()=='ae166e8b11407704ff33825617c92e69b72975ef7e5eb0fb19322c084f63f186','scope identity')
    cuts={}
    for line in raw.decode('utf-8').splitlines():
        e,i,markers=line.split('\t')
        matches=[k for k in selected if k[1]==e]
        need(len(matches)==1,'ambiguous scene identity')
        k=tuple(matches[0]);row=cuts.setdefault(k,{'key':list(k),'cuts':{}})
        need(i not in row['cuts'],'duplicate turn')
        row['cuts'][i]=markers.split('|')
    need(len(cuts)==39 and sum(len(v) for x in cuts.values() for v in x['cuts'].values())==236,'reviewed cuts')
    need(not set(cuts)&{tuple(x['key']) for x in old},'prior cuts overwritten')
    q=j.audit(a.original,scope,old+list(cuts.values()))
    need(q['counts']=={'prepared_native_not_installed':61,'blocked':90},'audit counts')
    need(q['physical_copies']==88 and not q['installed'],'physical counts')
    qa=json.loads((HERE/'QA_NATIVE.json').read_text(encoding='utf-8'))
    bykey={tuple(x['key']):x for x in q['rows']}
    for x in qa['new_entries']:
        v=bykey[tuple(x['key'])]
        need(v['state']=='prepared_native_not_installed' and v['source_sha256']==x['source_sha256'] and v['target_sha256']==x['target_sha256'],'native target mismatch')
    with a.report.open('x',encoding='utf-8') as f:json.dump(q,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in q.items() if k not in ('rows','diagnostics')},indent=2))
if __name__=='__main__':main()
