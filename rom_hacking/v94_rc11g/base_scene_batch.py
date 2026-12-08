#!/usr/bin/env python3
"""RC11G: reviewed large base-game scenes; unique native-row alignment, reversible spans."""
import argparse,collections,hashlib,json,pathlib,struct,sys
P=pathlib.Path
HERE=P(__file__).resolve().parent
RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11f'))
import base_batch as f
mass=f.mass;prev=mass.prev;ac=mass.ac;np=mass.np;need=mass.need
PRIOR="c9a49ad3960b31da4da4aad7a7f7e84bd7a42587f2bbc3787f7a07ec2a9c5123"
INV="25470d620b42699e5ecb141d1c635580b4a34a24"
CUTS_SHA="aa7fec033541745487949171d29f3685118c3dd36bcb6d6211755b95a42a213a"
KEY_SHA="7de3adbc1b74f39cc8663bee33b21b7826b38d95f2dc9f9bc994721ee20fbe10"
PLAN_SHA="195a5293f3281fdc01c53ee7a579138351b2a8ab6438eccccd1fb1f946985da6"
def unique_align(r,jp):
    first=[];i=0
    for x in jp:
        while i<len(r) and r[i][2]!=x:i+=1
        need(i<len(r),"row alignment");first.append(i);i+=1
    last=[];i=len(r)-1
    for x in reversed(jp):
        while i>=0 and r[i][2]!=x:i-=1
        need(i>=0,"reverse row alignment");last.append(i);i-=1
    need(first==last[::-1],"ambiguous alignment")
    return first
def prepare(original,prior):
    need(ac.fsha(original)==ac.ISO and ac.fsha(prior)==PRIOR,"ISO pins")
    orig,_,_=ac.unpack_talks(original);cur,_,_=ac.unpack_talks(prior)
    rr={n:ac.records(t) for n,t in orig.items()}
    inv=np.pinned(RH/'v94_rc11f/NARRATIVE_INTEGRATION_INVENTORY.json',INV)
    pending={tuple(x['key']) for x in inv['entries'] if x['rc11f_state']=='pending_base'}
    need(len(pending)==359,"pending base count")
    raw=(HERE/'REVIEWED_CUTS.json').read_bytes()
    need(ac.sha(raw)==CUTS_SHA,"cuts pin");cuts=json.loads(raw)
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    entries=[((s['id'],*e[:4]),e) for s in master['narrative']['sections'] for e in s['entries']]
    labels={l for _,e in entries for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for _,e in entries for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,cnt in freq.items() if cnt>=2 and not l.startswith('[') and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    res,_,_=prev.c.ch.fo.font(prev.c.read(original,511639552,5012594));_,a2,e2=prev.c.ch.ex.font_extra(res)
    def adv(x):
        if x in mass.FIX or x in '“”〈〉':
            a,b=x.encode('cp932');i=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,"glyph");return 15
        return a2(x)
    def enc(s):return b''.join(x.encode('cp932') if x in mass.FIX or x in '“”〈〉' else e2(x) for x in s)
    old={rr[k[2]][int(k[3])][2] for k,e in entries if not k[0].startswith('DLC') and k not in pending}
    bybody={};report=[]
    for k,e in entries:
        if k not in pending or k[1] not in cuts:continue
        ev,o,b=rr[k[2]][int(k[3])]
        need((ev,o)==(int(k[1]),int(k[4],16)),"record key")
        r=np.native_rows(b);j=np.jp_turns(e[6],labels);s=np.es_turns(e[7],len(j),known)
        idx=unique_align(r,[l for _,ls in j for l in ls]);selected=[r[i] for i in idx]
        omitted=[x for i,x in enumerate(r) if i not in idx]
        need(all(not x[2].strip() or (len(x[2])<=3 and (x[2][0]=='d' or len(x[2])==1)) for x in omitted),"unmatched visible row")
        sp,proof,blanks=mass.plan(b,e,j,s,selected,{int(i):v for i,v in cuts[k[1]].items()},adv,enc)
        need(not any(a<z0 and z>a0 for a,z,_ in sp for a0,z0,_ in omitted),"omitted overlap")
        need(b not in old and b not in bybody,"prior or competing identity")
        new=prev.replacement(b,sp);bybody[b]=new
        report.append(dict(key=list(k),original_sha256=ac.sha(b),new_sha256=ac.sha(new),groups=proof,native_blanks_preserved=blanks,omitted_exact_bytes=[[a,z,b[a:z].hex()] for a,z,t in omitted]))
    report.sort(key=lambda x:x['key'])
    need(len(report)==66 and len(bybody)==66,"batch count")
    need(ac.sha('\n'.join('|'.join(x['key']) for x in report).encode())==KEY_SHA,"key set")
    need(ac.sha('\n'.join('|'.join(x['key'])+'|'+x['original_sha256']+'|'+x['new_sha256'] for x in report).encode())==PLAN_SHA,"exact plan digest")
    changes=collections.defaultdict(dict)
    for n,rs in rr.items():
        cr=ac.records(cur[n])
        for i,(ev,o,b) in enumerate(rs):
            if b in bybody:
                need(cr[i][2]==b and cr[i][0]==ev,"prior physical conflict");changes[n][i]=bybody[b]
    need(sum(map(len,changes.values()))==96,"physical copies")
    # Keep TALK00 within the original decoded extent, including FontB alignment.
    n='talk00.dat';cr=ac.records(cur[n])
    projected=len(cur[n])+sum(len(v)-len(cr[i][2]) for i,v in changes[n].items())
    need(projected-len(orig[n])==1169,"TALK00 capacity audit")
    deferred=[x for x in report if x['key']==['EXTRA','1446',n,'1669','0x3D162']]
    need(len(deferred)==1 and cr[1669][0]==1446,"capacity deferral identity")
    need(len(changes[n][1669])-len(cr[1669][2])==1180,"capacity deferral size")
    del changes[n][1669]
    need(sum(map(len,changes.values()))==95,"installed copies")
    for x in report:x['state']='deferred_capacity' if x in deferred else 'installed_static'
    return orig,cur,changes,report
def build(original,prior,out):
    old_prepare,old_prior=f.prepare,f.PRIOR
    try:
        f.prepare=prepare;f.PRIOR=PRIOR
        q=f.build(original,prior,out)
    finally:f.prepare=old_prepare;f.PRIOR=old_prior
    q.update(base_before=1225,base_new=65,base_total=1290,base_pending=294,dlc_unchanged=39,total_static=1329,base_physical_changes=95,prepared=66,deferred_capacity=1)
    return q
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('original','prior','output','report'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();need(not a.report.exists(),"new report")
    q=build(a.original,a.prior,a.output)
    with a.report.open('x') as g:json.dump(q,g,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in q.items() if k!='blocks'},ensure_ascii=False,indent=2))
