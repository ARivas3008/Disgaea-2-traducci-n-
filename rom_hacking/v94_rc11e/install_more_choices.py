#!/usr/bin/env python3
"""RC11E: preserve page counts for twelve previously blocked native choice records."""
import argparse,collections,json,pathlib,re,struct,sys
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path.insert(0,str(RH/'v94_rc11d'))
import mass_reinsert as mass
prev=mass.prev;ac=mass.ac;np=mass.np;st=mass.st;need=mass.need
PRIOR='3192e5784d6120908b38d0dabc04b4fae3580d019f28b50ffdaf16f7ab14efc4'
PINS=['02b4d7836c05d3c04dbed37b3c18b1c7cf7d60cbf921b8c5bd3cc7ca8f11c478','422b0018e256a4d13b34b018334d73a8d59854cb1daae097e94a95105501db6e','501d9e7ccbfb01b5cabd072e18899c13a093208219b7494c22b3fdf40801430e','e0cf04e8bc3d7f6716133ceb41b08aeb2183643d4a12a5a5e2dca06419a37181','ef183a6f007af6688264147567456f8929feafba1b3d71ca5b219362131ef6c4']
KEYS=[
('EXTRA','2002752','talk01_jp.dat','272','0x12CA8'),
('EXTRA','2003213','talk17_jp.dat','157','0x759B'),
('EXTRA','3005001','talk00.dat','1263','0x27818'),
('EXTRA','3006001','talk00.dat','1273','0x27C08'),
('EXTRA','3007001','talk00.dat','1278','0x27E85'),
('EXTRA','3008001','talk00.dat','1281','0x2803A'),
('EXTRA','3009001','talk00.dat','1284','0x281ED'),
('EXTRA','3014001','talk00.dat','1287','0x283A2'),
('EXTRA','3036001','talk00.dat','1352','0x2AA12'),
('EXTRA','3037001','talk00.dat','1357','0x2AF41'),
('EXTRA','3037005','talk00.dat','1356','0x2AC0F'),
('EXTRA','4000001','talk00.dat','1384','0x2B89C')]
def prepare(original,prior,qa,dlc_original,dlc_prior):
    need(ac.fsha(prior)==PRIOR,'prior ISO')
    orig,rr,dos,previous,q=mass.audit(original,dlc_original)
    cur,_,_=ac.unpack_talks(prior)
    remaining={tuple(x['key']) for x in q['entries'] if x['state']=='blocked'}
    need(set(KEYS)<=remaining,'prior master coverage')
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    entries=[((s['id'],*e[:4]),e) for s in master['narrative']['sections'] for e in s['entries']]
    lookup=dict(entries)
    labels={l for _,e in entries for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for _,e in entries for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,cnt in freq.items() if cnt>=2 and not l.startswith('[') and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    res,_,_=prev.c.ch.fo.font(prev.c.read(original,511639552,5012594));_,a2,e2=prev.c.ch.ex.font_extra(res)
    def adv(x):
        if x in mass.FIX:
            a,b=x.encode('cp932');i=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,'glyph');return 15
        return a2(x)
    def enc(s):return b''.join(x.encode('cp932') if x in mass.FIX else e2(x) for x in s)
    def clean(s):return re.sub(r'\[(['+re.escape(''.join(sorted(mass.FIX)))+r'])\]',r'\1',s)
    bybody={};report=[]
    for k in KEYS:
        e=lookup[k];ev,o,b=rr[k[2]][int(k[3])]
        need((ev,o)==(int(k[1]),int(k[4],16)) and not set(e[6]+e[7])&mass.DYN,'key or dynamic')
        rows=np.native_rows(b);j=np.jp_turns(e[6],labels);s=np.es_turns(e[7],len(j),known)
        need([x[2] for x in rows]==[l for _,ls in j for l in ls],'Japanese inventory')
        marks=[i+1 for i,(x,y) in enumerate(zip(rows,rows[1:])) if len(b[x[1]:y[0]])==2 and b[x[1]]==20]
        need(len(marks)==1,'choice boundary');ix=marks[0];n=b[rows[ix-1][1]+1]
        need(n>=2 and ix+n==len(rows),'choice count')
        need(all(b[x[1]:y[0]] in (b'',b'\x02') for x,y in zip(rows[:ix],rows[1:ix])),'prompt opaque')
        need(all(b[x[1]:y[0]].endswith(b'\x14') for x,y in zip(rows[ix:],rows[ix+1:])),'option separators')
        txt=[l for _,ls in s for l in ls];need(len(txt)>n,'target options')
        prompt=' '.join(txt[:-n]);opts=txt[-n:]
        need(all(x[2].startswith(('・','→','←')) and y.startswith(x[2][0]) for x,y in zip(rows[ix:],opts)),'choice alignment')
        need([c for _,_,u in rows[:ix] for c in u if c in mass.FIX]==[c for c in prompt if c in mass.FIX],'prompt symbols')
        prompt=clean(prompt);pg=mass.layout_native(prompt,b,rows[:ix],20,False,adv,enc)
        need(len(pg)==1+sum(b[x[1]:y[0]]==b'\x02' for x,y in zip(rows[:ix],rows[1:ix])) and ' '.join(l for p in pg for l in p)==prompt,'prompt pages/text')
        need(all(1<=len(p)<=3 and all(sum(map(adv,l))<=340 and len(enc(l))+1<=101 for l in p) for p in pg),'prompt layout')
        spans=[(rows[0][0],rows[ix-1][1],b'\x02'.join(b''.join(b'\x01'+enc(l)+b'\0' for l in p) for p in pg))]
        widths=[];sizes=[]
        for (a,z,jp),t in zip(rows[ix:],opts):
            need([c for c in jp if c in mass.FIX]==[c for c in t if c in mass.FIX],'option symbols')
            t=clean(t)
            pay=b''.join(c.encode('cp932') if c in '・→←' else enc(c) for c in t)
            width=sum(15 if c in '・→←' else adv(c) for c in t)
            need(len(pay)+1<=55 and width<=272 and not any(c<32 for c in pay),'option capacity')
            widths.append(width);sizes.append(len(pay)+1);spans.append((a,z,b'\x01'+pay+b'\0'))
        need(b not in previous and b not in bybody,'prior overlay collision')
        new=prev.replacement(b,spans);bybody[b]=new
        report.append(dict(key=list(k),original_sha256=ac.sha(b),new_sha256=ac.sha(new),options=n,prompt_pages=len(pg),option_widths=widths,option_bytes=sizes))
    # All previous records, including any exact aliases, must remain unchanged.
    changes=collections.defaultdict(dict);eds=[];dchanges=[]
    for name,rs in rr.items():
        cr=ac.records(cur[name])
        for i,(ev,o,b) in enumerate(rs):
            if b in bybody:
                need(cr[i][2]==b and cr[i][0]==ev,'base conflict');changes[name][i]=bybody[b]
    for (lo,hi,eh,sh),pin,dr in zip(prev.ra.VARIANTS,PINS,dos):
        ed=(dlc_prior/f'DL_JP_{lo:02d}.EDAT').read_bytes()
        need(ac.sha(ed)==pin and all((dlc_prior/f'DL_JP_{i:02d}.EDAT').read_bytes()==ed for i in range(lo,hi)),'DLC pin')
        cr=ac.records(st.assets(st.decode(st.get(ed)))['talk00.dat']);cc={}
        for i,(ev,o,b) in enumerate(dr):
            if b in bybody:
                need(cr[i][2]==b and cr[i][0]==ev,'DLC conflict');cc[i]=bybody[b]
        need(len(cc)==10,'DLC alias count');dchanges.append(cc);eds.append((lo,hi,ed))
    need(len(report)==12 and sum(x['options'] for x in report)==33 and sum(map(len,changes.values()))==27,'batch count')
    return orig,cur,changes,eds,dchanges,report,{}
def build(original,prior,dlc_original,dlc_prior,out,dlc_out):
    old=prev.prepare
    try:
        prev.prepare=prepare;q=prev.build(original,prior,None,dlc_original,dlc_prior,out,dlc_out)
    finally:prev.prepare=old
    q.update(prior_keys=1198,new_base=12,new_dlc=0,total_static=1210,pending=494,base_physical_changes=27)
    return q
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('original','prior','dlc_original','dlc_prior','output','dlc_output','report'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();need(not a.report.exists(),'new report')
    q=build(a.original,a.prior,a.dlc_original,a.dlc_prior,a.output,a.dlc_output)
    with a.report.open('x') as f:json.dump(q,f,ensure_ascii=False,indent=2)
    print(json.dumps(q,ensure_ascii=False,indent=2))
