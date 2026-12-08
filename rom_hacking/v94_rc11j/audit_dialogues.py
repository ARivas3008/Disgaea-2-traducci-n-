#!/usr/bin/env python3
"""RC11J native dialogue audit, based on the pinned master and original ISO.
No executable, DLC or cumulative output is modified by this script.
"""
import argparse,collections,difflib,hashlib,json,pathlib,struct,sys
P=pathlib.Path; HERE=P(__file__).resolve().parent; RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11d'))
import mass_reinsert as mass
prev=mass.prev; ac=mass.ac; np=mass.np; need=mass.need

def audit(original,scope,cuts):
    need(ac.fsha(original)==ac.ISO,'original ISO hash')
    orig,ph,sh=ac.unpack_talks(original)
    need(ph=='9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812' and sh=='16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18','resource hashes')
    rr={n:ac.records(t) for n,t in orig.items()}
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    entries={(s['id'],*e[:4]):e for s in master['narrative']['sections'] for e in s['entries']}
    labels={l for e in entries.values() for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for e in entries.values() for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,c in freq.items() if c>=2 and not l.startswith('[') and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    res,_,_=prev.c.ch.fo.font(prev.c.read(original,511639552,5012594));_,a2,e2=prev.c.ch.ex.font_extra(res)
    fixed=mass.FIX|set('“”〈〉')
    def adv(c):
        if c in fixed:
            a,b=c.encode('cp932');i=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,'fixed glyph');return 15
        return a2(c)
    def enc(t):return b''.join(c.encode('cp932') if c in fixed else e2(c) for c in t)
    bodies={};owners=collections.defaultdict(list);copies=collections.defaultdict(list)
    for k in entries:
        if k[0].startswith('DLC'):continue
        ev,o,b=rr[k[2]][int(k[3])];need((ev,o)==(int(k[1]),int(k[4],16)),'master identity');bodies[k]=b;owners[b].append(k)
    for n,rs in rr.items():
        for i,(ev,o,b) in enumerate(rs):copies[b].append((n,i,ev))
    index={(k[2],int(k[3])):k for k in bodies}
    selected={tuple(x['key']) for x in scope['entries'] if not x['menu_candidate']}
    need(selected<=set(bodies),'scope master keys')
    need(len(selected)==151,'scope count')
    selected_cuts={tuple(x['key']):{int(i):v for i,v in x['cuts'].items()} for x in cuts}
    results=[]; diagnostics=[]; plans={}
    for k in sorted(selected):
        e=entries[k];b=bodies[k];rows=np.native_rows(b);j=np.jp_turns(e[6],labels);s=np.es_turns(e[7],len(j),known);jp=[l for _,ls in j for l in ls];nr=[x[2] for x in rows]
        q=dict(key=list(k),source_sha256=ac.sha(b),native_rows=len(rows),master_rows=len(jp),physical_copies=len(copies[b]),jp_turns=len(j),es_turns=len(s));results.append(q)
        try:
            need(not set(e[6]+e[7])&mass.DYN,'dynamic');need(len(j)==len(s),'turn count');need(all(n!='talk00.dat' for n,i,v in copies[b]),'TALK00 alias');need(set(owners[b])<=selected,'previous owner conflict')
            need(not any(len(b[x[1]:y[0]])==2 and b[x[1]]==20 for x,y in zip(rows,rows[1:])),'menu')
            # Unique sequence alignment: omit only native whitespace, never text.
            r=rows;omitted=[]
            if nr!=jp:
                matches=[]
                def align(i,p,path):
                    if len(matches)>1:return
                    if i==len(rows):
                        if p==len(jp):matches.append(path)
                        return
                    if p<len(jp) and rows[i][2]==jp[p]:align(i+1,p+1,path+[i])
                    if not rows[i][2].strip():align(i+1,p,path)
                align(0,0,[]);need(len(matches)==1,'row alignment');r=[rows[i] for i in matches[0]];omitted=[x for i,x in enumerate(rows) if i not in matches[0]]
            spans,proof,blanks=mass.plan(b,e,j,s,r,selected_cuts.get(k,{}),adv,enc)
            need(not any(a<z0 and z>a0 for a,z,_ in spans for a0,z0,_ in omitted),'omitted blank overlap')
            new=prev.replacement(b,spans);need(new!=b,'no change')
            if b in plans:need(plans[b][0]==new,'target conflict')
            plans[b]=(new,copies[b]);q.update(state='prepared_native_not_installed',target_sha256=ac.sha(new),delta=len(new)-len(b),groups=len(proof),pages=sum(x['pages'] for x in proof),rows=sum(x['rows'] for x in proof),max_width=max(x['max_width'] for x in proof),blanks_preserved=blanks+len(omitted))
        except (ValueError,KeyError,IndexError,UnicodeError) as ex:
            q.update(state='blocked',reason=str(ex));diag=dict(key=list(k),reason=str(ex),diff=[(tag,a,z,c,d,nr[a:z],jp[c:d]) for tag,a,z,c,d in difflib.SequenceMatcher(None,nr,jp,autojunk=False).get_opcodes() if tag!='equal'],turns=[])
            if nr==jp and len(j)==len(s):
                p=0
                for i,((_,ls),(_,ts)) in enumerate(zip(j,s)):
                    g=rows[p:p+len(ls)];p+=len(ls);gs=[]
                    for group in mass.groups(b,g):
                        import itertools
                        gs.extend(list(it) for blank,it in itertools.groupby(group,lambda x:not x[2].strip()) if not blank)
                    if len(gs)!=1 or len(ts)!=1:diag['turns'].append(dict(i=i,jp=[[x[2] for x in g] for g in gs],es=ts))
            diagnostics.append(diag)
    # A shared source is only eligible if all editorial owners produced an identical target.
    for b in list(plans):
        qs=[q for q in results if tuple(q['key']) in owners[b]]
        if any(q['state']!='prepared_native_not_installed' for q in qs):
            del plans[b]
            for q in qs:
                if q['state']=='prepared_native_not_installed':q.update(state='blocked',reason='shared owner blocked')
    counts=dict(collections.Counter(q['state'] for q in results));growth=collections.Counter()
    for b,(new,locs) in plans.items():
        for n,i,v in locs:growth[n]+=len(new)-len(b)
    return dict(counts=counts,blocked=dict(collections.Counter(q['reason'] for q in results if q['state']=='blocked')),physical_copies=sum(len(locs) for new,locs in plans.values()),growth_by_member=dict(growth),rows=results,diagnostics=diagnostics,base_only=True,installed=0,runtime_certified=False,release_allowed=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=P);p.add_argument('scope',type=P);p.add_argument('report',type=P);p.add_argument('--cuts',type=P);a=p.parse_args()
    q=audit(a.original,json.loads(a.scope.read_text()),json.loads(a.cuts.read_text()) if a.cuts else [])
    a.report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k not in ('rows','diagnostics')},indent=2))
