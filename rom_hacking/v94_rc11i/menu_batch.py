#!/usr/bin/env python3
"""RC11I menu display diagnostic. Exact original input; optional RC11G.
The 37 display-only variants are not part of the approved master.
No DLC changes. Never certify runtime based on this static audit.
"""
import argparse,collections,json,pathlib,struct,sys
P=pathlib.Path
HERE=P(__file__).resolve().parent
RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11h'))
import base_preflight as h
g=h.g;mass=h.mass;prev=h.prev;ac=h.ac;np=h.np;need=h.need
REVIEW='9ab15d7c7701ce381fb05ce390c35f225af5aca1'
EXPECTED='540b3759e5a85a1ac6b144dc9625d0b2e1d94b5214e45531e0d407cb3d69487f'

def replacement(body,spans):
    out=bytearray();pos=0;opaque=[]
    for a,z,pay in spans:
        need(pos<=a<z<=len(body),'span bounds')
        opaque.append(body[pos:a]);out.extend(body[pos:a]);out.extend(pay);pos=z
    opaque.append(body[pos:]);out.extend(body[pos:])
    pos=outpos=0
    for a,z,pay in spans:
        need(out[outpos:outpos+a-pos]==body[pos:a],'opaque gap')
        outpos+=a-pos+len(pay);pos=z
    need(out[outpos:]==body[pos:],'opaque tail')
    return bytes(out),ac.sha(b''.join(opaque))

def audit(original,prior=None):
    need(ac.fsha(original)==ac.ISO,'original ISO pin')
    if prior is not None:need(ac.fsha(prior)==h.PRIOR,'RC11G ISO pin')
    review=np.pinned(HERE/'MENU_DISPLAY_REVIEW.json',REVIEW)
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    inv=np.pinned(RH/'v94_rc11g/NARRATIVE_INTEGRATION_INVENTORY.json',h.INV)
    entries={(s['id'],*e[:4]):e for s in master['narrative']['sections'] for e in s['entries']}
    pending={tuple(x['key']) for x in inv['entries'] if x['rc11g_state'] in ('pending_base','deferred_capacity')}
    reviewed={tuple(x['key']):x for x in review['entries']}
    need(len(reviewed)==37 and set(reviewed)<=pending,'pending menu scope')
    orig,_,_=ac.unpack_talks(original)
    cur,_,_=ac.unpack_talks(prior) if prior else (None,None,None)
    rr={n:ac.records(t) for n,t in orig.items()}
    cr={n:ac.records(t) for n,t in cur.items()} if cur is not None else None
    copies=collections.defaultdict(list);owners=collections.defaultdict(list)
    for n,rs in rr.items():
        for i,(ev,o,b) in enumerate(rs):copies[b].append((n,i,ev))
    for k in entries:
        if not k[0].startswith('DLC'):
            ev,o,b=rr[k[2]][int(k[3])]
            need((ev,o)==(int(k[1]),int(k[4],16)),'original key')
            owners[b].append(k)
    res,_,_=prev.c.ch.fo.font(prev.c.read(original,511639552,5012594))
    need(ac.sha(res['fontB.fnt'])=='6e369bd16085fc03caae0a2c0f9a4d25295ca7acfb2e202206d1e8543abd6a89','font index')
    need(ac.sha(res['fontB.ftd'])=='93c34ea362c9db7b3be4651d814c08cf054ad92e3666a9d3c7eb60687fafa3a5','font metric')
    _,adv0,enc0=prev.c.ch.ex.font_extra(res)
    def adv(c):
        if c in '・→←':
            a,b=c.encode('cp932');i=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,'menu glyph')
            return 15
        return adv0(c)
    def enc(t):return b''.join(c.encode('cp932') if c in '・→←' else enc0(c) for c in t)
    plans={};report=[]
    for k,x in sorted(reviewed.items(),key=lambda v:(v[0][2],int(v[0][3]))):
        ev,o,body=rr[k[2]][int(k[3])]
        rows=[]
        for a,z,t in np.native_rows(body):
            if body[a:z]==b'\x01'+t.encode('cp932')+b'\0':rows.append((a,z,t))
        need([t for a,z,t in rows]==x['jp'],'exact JP rows')
        # Independently reconcile the pinned editorial entry. A native row
        # absent from the master is explicitly recorded, not silently omitted.
        jp=[l for l in entries[k][6].strip().splitlines() if l and not l.endswith('：')]
        es=[l for l in entries[k][7].strip().splitlines() if l and not l.endswith(':')]
        import re
        es=[re.sub(r'^(?:Interlocutor no identificado \([^)]+\)|Prinny|Adell|Axel): ','',l) for l in es]
        if 'missing_master_row' in x:
            need(k[2]=='talk01_jp.dat' and k[3] in ('105','121'),'missing row scope')
            jp.insert(4,'・ＲＡＲＩＴＹ');es.insert(4,'・Rareza')
        need(jp==x['jp'] and es[0]==x['prompt'],'master reconciliation')
        need([review['display_overrides'].get(t,t) for t in es[1:]]==x['options'],'display reconciliation')
        marks=[i+1 for i,(a,z) in enumerate(zip(rows,rows[1:])) if len(body[a[1]:z[0]])==2 and body[a[1]]==20]
        need(len(marks)==1,'unique selector');ix=marks[0]
        opts=x['options'];count=body[rows[ix-1][1]+1]
        gaps=[body[a[1]:z[0]] for a,z in zip(rows[ix:],rows[ix+1:])]
        need(len(rows)==ix+len(opts),'selector row count')
        need(all(body[a[1]:z[0]]==b'' for a,z in zip(rows[:ix],rows[1:ix])),'prompt page boundary')
        need(count==len(opts) or (count+1==len(opts) and gaps and gaps[-1].endswith(b'\x14\x01') and rows[-1][2]=='・終わる'),'selector count')
        need(all(v.endswith(b'\x14') for v in gaps[:-1]) and (not gaps or gaps[-1].endswith((b'\x14',b'\x14\x01'))),'selector action')
        need(all(a[2][0]==t[0] for a,t in zip(rows[ix:],opts) if a[2].startswith(('・','←','→'))),'selector marker')
        lines=mass.rows_for(x['prompt'],adv,enc)
        need(1<=len(lines)<=3 and ' '.join(lines)==x['prompt'],'prompt layout')
        widths=[sum(map(adv,t)) for t in opts];sizes=[len(enc(t))+1 for t in opts]
        need(max(widths)<=272 and max(sizes)<=55,'option bounds')
        spans=[(rows[0][0],rows[ix-1][1],b''.join(b'\x01'+enc(t)+b'\0' for t in lines))]
        spans.extend((a,z,b'\x01'+enc(t)+b'\0') for (a,z,_),t in zip(rows[ix:],opts))
        new,opaque=replacement(body,spans)
        locs=copies[body]
        need(all(n!='talk00.dat' for n,i,v in locs),'TALK00 alias')
        need(set(owners[body])<=set(reviewed),'unreviewed shared master identity')
        q=dict(key=list(k),member=k[2],index=int(k[3]),event=ev,source_sha256=ac.sha(body),
               target_sha256=ac.sha(new),opaque_sha256=opaque,state='prepared_native_not_installed',
               options=len(opts),declared_options=count,prompt_rows=len(lines),physical_copies=len(locs),
               max_option_px=max(widths),max_option_bytes=max(sizes),delta=len(new)-len(body))
        report.append(q)
        if body in plans:
            need(plans[body][0]==new,'shared target conflict');plans[body][2].append(q)
        else:plans[body]=(new,locs,[q])
    keys=('member','index','event','source_sha256','target_sha256','opaque_sha256')
    serial='\n'.join('|'.join(str(x[k]) for k in keys) for x in report)
    need(ac.sha(serial.encode())==EXPECTED,'local native plan digest')
    need(len(report)==37 and len(plans)==33 and sum(len(x[1]) for x in plans.values())==440,'unique copies')
    changes=collections.defaultdict(dict)
    if cr is not None:
        sizes={n:len(t) for n,t in cur.items()}
        for body,(new,locs,qs) in plans.items():
            if not all(cr[n][i][0]==v and cr[n][i][2]==body for n,i,v in locs):
                for q in qs:q['state']='prior_physical_conflict'
                continue
            delta=collections.Counter()
            for n,i,v in locs:delta[n]+=len(new)-len(body)
            if any(sizes[n]+z>len(orig[n]) for n,z in delta.items()):
                for q in qs:q['state']='deferred_capacity'
                continue
            for n,i,v in locs:
                need(i not in changes[n],'competing target');changes[n][i]=new
            for n,z in delta.items():sizes[n]+=z
            for q in qs:q['state']='capacity_checked_not_installed'
    return orig,cur,changes,report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=P);p.add_argument('report',type=P)
    p.add_argument('--prior',type=P);p.add_argument('--output',type=P)
    p.add_argument('--accept-display-overrides',action='store_true')
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();need(not a.report.exists(),'new report')
    if a.output:
        need(a.accept_display_overrides,'explicit display-only approval required')
        old=h.audit
        try:
            h.audit=audit
            rows,meta=h.build(a.original,a.prior,a.output)
        finally:h.audit=old
    else:rows=audit(a.original,a.prior)[-1];meta={}
    counts=dict(collections.Counter(x['state'] for x in rows))
    q=dict(version='RC11I diagnostic',counts=counts,base_static=1290+counts.get('installed_static',0),
           dlc_modified=0,master_unchanged=True,runtime_certified=False,release_allowed=False,entries=rows,**meta)
    with a.report.open('x',encoding='utf-8') as f:json.dump(q,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in q.items() if k!='entries'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
