#!/usr/bin/env python3
"""RC11H base-only preflight and conservative PACK-only diagnostic builder.

Requires the local Japanese original and, for building, exact RC11G.
No DLC inputs, no runtime claims, no distribution approval.
"""
import argparse, collections, json, pathlib, shutil, struct, sys
P=pathlib.Path
HERE=P(__file__).resolve().parent
RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11g'))
import base_scene_batch as g
f=g.f; mass=g.mass; prev=g.prev; ac=g.ac; np=g.np; need=g.need
PRIOR='02e43177b5431f80996fc066eeb7df197164a2de60ab6e46abe5e825a7b12058'
INV='f75b28222ea2428262dbe8dcb820ee34c525a0d9'
PACK_OFFSET=508264448
PACK_SIZE=3362798

def dynamic_marks(body,rows):
    marks=[]
    for a,z,t in rows:
        pos=a+1
        for c in t:
            cb=c.encode('cp932')
            if c in mass.DYN:
                need(body[pos:pos+len(cb)]==cb,'native dynamic bytes')
                marks.append((c,pos,cb.hex()))
            pos+=len(cb)
        need(pos==z-1,'native row length')
    return marks

def audit(original,prior=None):
    need(ac.fsha(original)==ac.ISO,'original ISO pin')
    if prior is not None: need(ac.fsha(prior)==PRIOR,'RC11G ISO pin')
    ref=json.loads((HERE/'BASE_PREFLIGHT.json').read_text(encoding='utf-8'))
    inv=np.pinned(RH/'v94_rc11g/NARRATIVE_INTEGRATION_INVENTORY.json',INV)
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    entries=[((s['id'],*e[:4]),e) for s in master['narrative']['sections'] for e in s['entries']]
    pending={tuple(x['key']) for x in inv['entries'] if x['rc11g_state'] in ('pending_base','deferred_capacity')}
    need(len(pending)==294 and not any(k[0].startswith('DLC') for k in pending),'base scope')
    need(len(entries)==1704,'master scope')
    orig,_,_=ac.unpack_talks(original)
    cur,_,_=ac.unpack_talks(prior) if prior is not None else (None,None,None)
    rr={n:ac.records(t) for n,t in orig.items()}
    cr={n:ac.records(t) for n,t in cur.items()} if cur is not None else None
    labels={l for _,e in entries for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for _,e in entries for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,c in freq.items() if c>=2 and not l.startswith('[') and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    res,_,_=prev.c.ch.fo.font(prev.c.read(original,511639552,5012594))
    _,a2,e2=prev.c.ch.ex.font_extra(res)
    fixed=mass.FIX|set('“”〈〉')
    def adv(c):
        if c in fixed:
            a,b=c.encode('cp932')
            i=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,'missing fixed glyph')
            return 15
        return a2(c)
    def enc(s):
        return b''.join(c.encode('cp932') if c in fixed else e2(c) for c in s)
    bodies={};owners=collections.defaultdict(list);copies=collections.defaultdict(list)
    for k,e in entries:
        if k[0].startswith('DLC'):continue
        v,o,b=rr[k[2]][int(k[3])]
        need((v,o)==(int(k[1]),int(k[4],16)),'master/native identity')
        bodies[k]=b;owners[b].append(k)
    for n,rs in rr.items():
        for i,(v,o,b) in enumerate(rs):copies[b].append((n,i,v))
    reviewed={tuple(x['key']):x for x in ref['reviewed_scenes']}
    ordered={tuple(x['key']):i for i,x in enumerate(ref['static']['ranked'])}
    report=[];plans=[];dyn_rows=[];token_counts=collections.Counter();patterns=set()
    for k,e in entries:
        if k not in pending:continue
        b=bodies[k];rows=np.native_rows(b)
        # CP932 roundtrip guard on every matched row, including dynamic markers.
        j=np.jp_turns(e[6],labels);s=np.es_turns(e[7],len(j),known)
        q=dict(key=list(k),source_sha256=ac.sha(b),native_rows=len(rows),jp_turns=len(j),es_turns=len(s))
        report.append(q)
        jp=[c for c in e[6] if c in mass.DYN];es=[c for c in e[7] if c in mass.DYN]
        if jp or es:
            marks=dynamic_marks(b,rows)
            need([x[0] for x in marks]==jp==es,'dynamic order')
            token_counts.update(jp)
            patterns.update(t for a,z,t in rows if set(t)&mass.DYN)
            dyn_rows.append((int(k[1]),int(k[3]),hex(int(k[4],16)).upper(),ac.sha(b),marks))
            q.update(state='dynamic_native_bound_not_executable',markers=marks)
            continue
        try:
            need(k[2]!='talk00.dat','TALK00 saturated')
            need(len(owners[b])==1,'shared master identity requires review')
            locs=copies[b]
            need(locs and all(n!='talk00.dat' for n,i,v in locs),'alias touches TALK00')
            need(len(j)==len(s),'turn mismatch')
            selected=rows
            if [x[2] for x in rows]!=[l for _,ls in j for l in ls]:
                need(k in reviewed,'unreviewed unmatched rows')
                idx=g.unique_align(rows,[l for _,ls in j for l in ls])
                selected=[rows[i] for i in idx]
                omitted=[x for i,x in enumerate(rows) if i not in idx]
                need(all(not t.strip() for a,z,t in omitted),'unmatched nonblank row')
            else:omitted=[]
            cuts={}
            if k in reviewed:
                need(ac.sha(b)==reviewed[k]['source_record_sha256'],'reviewed source hash')
                cuts={int(i):v for i,v in reviewed[k]['cuts'].items()}
            else:
                # Only automatically accept simple turn boundaries. Opaque
                # multi-group interventions require explicit editorial cuts.
                p=0
                for (_,ls),(_,ts) in zip(j,s):
                    grp=selected[p:p+len(ls)];p+=len(ls)
                    need(len(mass.groups(b,grp))==1 and all(x[2].strip() for x in grp),'manual scene boundary')
                need(p==len(selected),'unconsumed source')
            # Menu opcodes are handled by the existing choice-specific route,
            # never by a generic dialogue replacement.
            need(not any(len(b[x[1]:y[0]])==2 and b[x[1]]==20 for x,y in zip(rows,rows[1:])),'choice-specific route')
            spans,proof,blanks=mass.plan(b,e,j,s,selected,cuts,adv,enc)
            need(not any(a<z0 and z>a0 for a,z,_ in spans for a0,z0,_ in omitted),'omitted row overlap')
            new=prev.replacement(b,spans)
            need(new!=b,'empty change')
            if cr is not None:
                need(all(cr[n][i][0]==v and cr[n][i][2]==b for n,i,v in locs),'prior physical conflict')
            q.update(state='prepared_static_not_installed',reviewed=k in reviewed,groups=proof,
                     blanks_preserved=blanks,target_sha256=ac.sha(new),physical_copies=len(locs),
                     delta_per_copy=len(new)-len(b))
            plans.append((k,b,new,locs,q))
        except (ValueError,KeyError,IndexError,UnicodeError) as ex:
            q.update(state='blocked',reason=str(ex))
    need(len(dyn_rows)==73 and token_counts=={'＃':97,'＄':72,'§':72} and len(patterns)==20,'dynamic inventory')
    dyn_rows.sort(key=lambda x:x[1])
    serial='\n'.join(f'{v}|{i}|{o}|{h}|'+','.join(f'{c}:{p}:{hx}' for c,p,hx in marks) for v,i,o,h,marks in dyn_rows)
    need(ac.sha(serial.encode())==ref['dynamic']['original_native_digest'],'physical dynamic digest')
    plans.sort(key=lambda x:(x[0] not in reviewed,ordered[x[0]]))
    changes=collections.defaultdict(dict)
    if cr is not None:
        sizes={n:len(t) for n,t in cur.items()}
        for k,b,new,locs,q in plans:
            deltas=collections.Counter()
            for n,i,v in locs:deltas[n]+=len(new)-len(b)
            if any(sizes[n]+d>len(orig[n]) for n,d in deltas.items()):
                q.update(state='deferred_capacity');continue
            need(all(i not in changes[n] for n,i,v in locs),'competing physical target')
            for n,i,v in locs:changes[n][i]=new
            for n,d in deltas.items():sizes[n]+=d
            q.update(state='capacity_checked_not_installed')
    return orig,cur,changes,report

def build(original,prior,output):
    need(prior is not None and not output.exists(),'new output and exact prior required')
    orig,cur,changes,report=audit(original,prior)
    need(bool(changes),'no eligible candidate')
    src=prev.c.read(original,PACK_OFFSET,PACK_SIZE)
    oldpack=prev.c.read(prior,PACK_OFFSET,PACK_SIZE)
    pack=bytearray(oldpack);expected={}
    for h in range(16,16+44*struct.unpack_from('<I',pack,12)[0],44):
        n=pack[h:h+32].split(b'\0')[0].decode()
        if n not in changes:continue
        o,z=struct.unpack_from('<II',src,h+32)
        oo,zz=struct.unpack_from('<II',pack,h+32)
        need(o==oo and len(orig[n])==z and len(cur[n])==zz,'PACK member identity')
        new=prev.c.compact.fixed_member(cur[n],changes[n],[],z)
        struct.pack_into('<I',pack,h+36,len(new))
        pack[o:o+z]=new.ljust(z,b'\0');expected[n]=new
    need(set(expected)==set(changes) and len(pack)==PACK_SIZE,'PACK coverage')
    try:
        with prior.open('rb') as a,output.open('xb') as b:shutil.copyfileobj(a,b,4<<20)
        with output.open('r+b') as b:b.seek(PACK_OFFSET);b.write(pack)
        actual,ph,sh=ac.unpack_talks(output)
        need(actual=={**cur,**expected},'TALK readback')
        need(prev.c.m.eboot(output)==prev.c.m.eboot(prior),'EBOOT / banks changed')
        need(output.stat().st_size==prior.stat().st_size,'ISO extent')
        for n,t in cur.items():
            a,b=ac.records(t),ac.records(actual[n])
            need(len(a)==len(b),'record count')
            for i,((ev,o,body),(v,oo,nb)) in enumerate(zip(a,b)):
                need(ev==v and nb==changes.get(n,{}).get(i,body),'physical record preservation')
        # Compare every byte outside the single fixed PACK extent.
        with prior.open('rb') as a,output.open('rb') as b:
            remaining=PACK_OFFSET
            while remaining:
                step=min(remaining,4<<20);need(a.read(step)==b.read(step),'pre-PACK change');remaining-=step
            a.seek(PACK_OFFSET+PACK_SIZE);b.seek(PACK_OFFSET+PACK_SIZE)
            while True:
                x=a.read(4<<20);y=b.read(4<<20);need(x==y,'post-PACK change')
                if not x:break
        for q in report:
            if q['state']=='capacity_checked_not_installed':q['state']='installed_static'
        return report,dict(iso_sha256=ac.fsha(output),pack_sha256=ph,start_sha256=sh)
    except BaseException:
        output.unlink(missing_ok=True);raise

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=P);p.add_argument('report',type=P)
    p.add_argument('--prior',type=P);p.add_argument('--output',type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args()
    need(not a.report.exists(),'new report required')
    if a.output: rows,meta=build(a.original,a.prior,a.output)
    else: rows=audit(a.original,a.prior)[-1];meta={}
    counts=dict(collections.Counter(x['state'] for x in rows))
    installed=counts.get('installed_static',0)
    q=dict(version='RC11H diagnostic',counts=counts,base_static=1290+installed,
           base_pending=294-installed,dlc_modified=0,runtime_certified=False,
           release_allowed=False,entries=rows,**meta)
    with a.report.open('x',encoding='utf-8') as out:json.dump(q,out,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in q.items() if k!='entries'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
