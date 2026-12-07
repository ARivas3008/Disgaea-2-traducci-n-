#!/usr/bin/env python3
"""RC11D: mass reviewed boundaries, native blank preservation and dynamic-token audit.
The audit does not certify PPSSPP or install dynamic expansion markers.
"""
import argparse, collections, hashlib, itertools, json, pathlib, re, struct, sys
P=pathlib.Path
HERE=P(__file__).resolve().parent
RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11c'))
import install_fixed as prev
ac=prev.ac;np=prev.np;st=prev.st;need=prev.need
DYN=prev.DYN;FIX=prev.FIX
INV='d7df40b177edca2a274544377713835b9ebf24ed'
CUTS='c8712e577e381494a380376a659bf95670018d63'
PRIOR='c6d09c183f0809aa42a76142cc013a99358a53eefa5000270fdeb92b305df1b4'
DLC_PINS=[
'410fd11afdf5c6563d01d8c24480ac600f86d69efbc6abfdad2bbd96a6d4fbc7',
'fcf0e37ebb455543c513a0ecb6550d02932cef1525f6cba0b30b6b8abaa3f7b9',
'9b05d636394b73e5953ea8cbada814b7a690fef69f9b8aeb15ba2433c0b6a1c2',
'176f0e7ef049ec3fec7566a0ad52bef19e47d1094b1d80b3ba6b5ecc8dd20a8f',
'279ba7943dfb5b17bb47c769af1e668672550a38e07cf7cae30a025691ce4b23']
def groups(b,r):
    gs=[]
    for x in r:
        if not gs or b[gs[-1][-1][1]:x[0]] not in (b'',b'\x02'):gs.append([])
        gs[-1].append(x)
    return gs
def cut_text(t,markers):
    pos=0;parts=[]
    for marker in markers:
        need(t.count(' '+marker)==1,'ambiguous cut')
        i=t.index(' '+marker);need(i>pos,'cut order')
        parts.append(t[pos:i]);pos=i+1
    parts.append(t[pos:]);need(' '.join(parts)==t,'cut text loss')
    return parts
def rows_for(t,adv,enc):
    need(t and all(t.split(' ')) and not any(c in t for c in '\r\n\0'),'text')
    def fits(s):return sum(map(adv,s))<=340 and len(enc(s))+1<=101
    lines=[];line=''
    for word in t.split(' '):
        need(fits(word),'word_bounds');s=(line+' ' if line else '')+word
        if fits(s):line=s
        else:lines.append(line);line=word
    lines.append(line)
    return lines
def layout_native(t,b,rs,terminal,filler,adv,enc):
    lines=rows_for(t,adv,enc);pg=[[]]
    for i,x in enumerate(rs):
        if i and b[rs[i-1][1]:x[0]]==b'\x02':pg.append([])
        pg[-1].append(x)
    shape=list(map(len,pg))
    if filler:
        need(max(shape)<=3 and len(lines)<=sum(shape),'filler_capacity')
        count=sum(shape)
    elif terminal not in (2,3):
        need(len(lines)<=3*len(shape),'special_capacity')
        count=max(len(lines),len(shape))
    else:return [lines[i:i+3] for i in range(0,len(lines),3)]
    while len(lines)<count:
        i=next((i for i,l in enumerate(lines) if ' ' in l),None)
        need(i is not None,'min_rows');lines[i:i+1]=lines[i].split(' ',1)
    if filler:
        out=[];i=0
        for n in shape:out.append(lines[i:i+n]);i+=n
        return out
    return [lines[i*len(lines)//len(shape):(i+1)*len(lines)//len(shape)] for i in range(len(shape))]
def plan(b,e,j,s,r,cuts,adv,enc):
    need(not set(e[6]+e[7])&DYN,'dynamic')
    need(len(j)==len(s),'turn_mismatch')
    need([x[2] for x in r]==[l for _,ls in j for l in ls],'row_mismatch')
    p=0;spans=[];proof=[];blanks=0
    for ti,((_,ls),(_,ts)) in enumerate(zip(j,s)):
        g=r[p:p+len(ls)];p+=len(ls);need(bool(g) and bool(ts),'empty_turn')
        parts=[]
        for grp in groups(b,g):
            for blank,it in itertools.groupby(grp,lambda x:not x[2].strip()):
                parts.append((blank,list(it)))
        texts=[x for blank,x in parts if not blank]
        blanks+=sum(len(x) for blank,x in parts if blank)
        need(bool(texts),'blank_only_turn')
        if ti in cuts:tx=cut_text(' '.join(ts),cuts[ti])
        elif len(texts)==1:tx=[' '.join(ts)]
        else:
            need(len(texts)==len(ts),'opaque_editorial');tx=ts
        need(len(texts)==len(tx),'manual_alignment')
        for rs,t in zip(texts,tx):
            a,z=rs[0][0],rs[-1][1]
            need(all(b[x:y]==b'\x01'+u.encode('cp932')+b'\0' for x,y,u in rs),'row_bytes')
            syms=[c for _,_,u in rs for c in u if c in FIX]
            need(syms==[c for c in t if c in FIX],'symbol_mismatch')
            t=re.sub(r'\[(['+re.escape(''.join(sorted(FIX)))+r'])\]',r'\1',t)
            terminal=b[z] if z<len(b) else -1
            need(terminal in (1,2,3,9,10,11),'terminal_'+str(terminal))
            filler=terminal==1 or any(x[1]==a and not x[2].strip() for x in g)
            pg=layout_native(t,b,rs,terminal,filler,adv,enc)
            need(' '.join(l for p in pg for l in p)==t,'text_loss')
            need(all(1<=len(p)<=3 and all(sum(map(adv,l))<=340 and len(enc(l))+1<=101 for l in p) for p in pg),'layout')
            payload=b'\x02'.join(b''.join(b'\x01'+enc(l)+b'\0' for l in p) for p in pg)
            spans.append((a,z,payload))
            proof.append(dict(span=[a,z],terminal=terminal,pages=len(pg),rows=sum(map(len,pg)),max_width=max(sum(map(adv,l)) for p in pg for l in p),payload_sha256=ac.sha(payload)))
    need(p==len(r) and bool(spans),'row_coverage')
    return spans,proof,blanks
def audit(original,dlc_original):
    need(ac.fsha(original)==ac.ISO,'ISO pin')
    orig,ph,sh=ac.unpack_talks(original)
    need(ph=='9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812' and sh=='16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18','resource pins')
    rr={n:ac.records(t) for n,t in orig.items()};dos=[]
    for lo,hi,eh,sh in prev.ra.VARIANTS:
        oe=(dlc_original/f'DL_JP_{lo:02d}.EDAT').read_bytes()
        need(ac.sha(oe)==eh and ac.sha(st.get(oe))==sh,'DLC pins')
        need(all((dlc_original/f'DL_JP_{i:02d}.EDAT').read_bytes()==oe for i in range(lo,hi)),'DLC copies')
        dos.append(ac.records(st.assets(st.decode(st.get(oe)))['talk00.dat']))
    inv=np.pinned(RH/'v94_rc11c/NARRATIVE_INTEGRATION_INVENTORY.json',INV)
    pending={tuple(x['key']) for x in inv['entries'] if x['rc11c_state']=='pending'}
    need(len(pending)==562,'pending count')
    cuts={tuple(x['key']):{int(i):v for i,v in x['cuts'].items()} for x in np.pinned(HERE/'REVIEWED_CUTS.json',CUTS)['entries']}
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    entries=[((s['id'],*e[:4]),e) for s in master['narrative']['sections'] for e in s['entries']]
    need(len(entries)==1704 and set(pending)<=set(k for k,e in entries),'master inventory')
    labels={l for _,e in entries for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for _,e in entries for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,cnt in freq.items() if cnt>=2 and not l.startswith('[') and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    res,_,_=prev.c.ch.fo.font(prev.c.read(original,511639552,5012594))
    _,a2,e2=prev.c.ch.ex.font_extra(res)
    def adv(x):
        if x in FIX:
            xx,yy=x.encode('cp932');i=96+((xx-0x81) if xx<0xe0 else xx-0xe0+31)*192+yy-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,'fixed glyph absent')
            return 15
        return a2(x)
    def enc(s):return b''.join(x.encode('cp932') if x in FIX else e2(x) for x in s)
    bodies={}
    for k,e in entries:
        v,o,b=(dos[0] if k[0].startswith('DLC') else rr[k[2]])[int(k[3])]
        need((v,o)==(int(k[1]),int(k[4],16)),'record key')
        bodies[k]=b
    prior_bodies={b for k,b in bodies.items() if k not in pending}
    bybody={};report=[];blocked=collections.Counter();tokens=collections.Counter();templates=set()
    for k,e in entries:
        if k not in pending:continue
        b=bodies[k];r=np.native_rows(b);j=np.jp_turns(e[6],labels);s=np.es_turns(e[7],len(j),known)
        row=dict(key=list(k),record_sha256=ac.sha(b),native_rows=len(r),jp_turns=len(j),es_turns=len(s),opaque_gaps=sum(b[x[1]:y[0]] not in (b'',b'\x02') for x,y in zip(r,r[1:])))
        if set(e[6]+e[7])&DYN:
            marks=[]
            for a,z,t in r:
                pos=a+1
                for c in t:
                    cb=c.encode('cp932')
                    if c in DYN:
                        need(b[pos:pos+len(cb)]==cb,'token bytes');marks.append([c,pos,cb.hex()]);tokens[c]+=1;templates.add(t)
                    pos+=len(cb)
            need([m[0] for m in marks]==[c for c in e[6] if c in DYN]==[c for c in e[7] if c in DYN],'dynamic order')
            row['dynamic_tokens']=marks
        try:
            spans,proof,blanks=plan(b,e,j,s,r,cuts.get(k,{}),adv,enc)
            new=prev.replacement(b,spans)
            need(b not in prior_bodies and b not in bybody,'identity collision')
            bybody[b]=new
            row.update(state='prepared_static',reviewed_cut=k in cuts,groups=proof,native_blanks_preserved=blanks,new_sha256=ac.sha(new))
        except (ValueError,KeyError,IndexError,UnicodeError) as x:
            row.update(state='blocked',reason=str(x));blocked[str(x)]+=1
        report.append(row)
    need(len(bybody)==56 and len(report)==562,'batch counts')
    need(sum(tokens.values())==401 and len(templates)==27,'dynamic inventory')
    q=dict(entries=report,prepared=56,blocked=dict(blocked),dynamic_tokens=dict(tokens),dynamic_templates=len(templates),base_physical_copies=sum(b in bybody for rs in rr.values() for ev,o,b in rs),dlc_physical_copies=[sum(b in bybody for ev,o,b in rs) for rs in dos],runtime_certified=False,release_allowed=False)
    return orig,rr,dos,bybody,q
def prepare(original,prior,qa,dlc_original,dlc_prior):
    need(ac.fsha(prior)==PRIOR,'prior ISO pin')
    orig,rr,dos,bybody,q=audit(original,dlc_original)
    cur,_,_=ac.unpack_talks(prior);changes=collections.defaultdict(dict);eds=[];dchanges=[]
    for n,rs in rr.items():
        cr=ac.records(cur[n])
        for i,(ev,o,b) in enumerate(rs):
            if b in bybody:
                need(cr[i][2]==b and cr[i][0]==ev,'prior base conflict');changes[n][i]=bybody[b]
    for (lo,hi,eh,sh),pin,dr in zip(prev.ra.VARIANTS,DLC_PINS,dos):
        ed=(dlc_prior/f'DL_JP_{lo:02d}.EDAT').read_bytes()
        need(ac.sha(ed)==pin and all((dlc_prior/f'DL_JP_{i:02d}.EDAT').read_bytes()==ed for i in range(lo,hi)),'prior DLC pins')
        cr=ac.records(st.assets(st.decode(st.get(ed)))['talk00.dat']);cc={}
        for i,(ev,o,b) in enumerate(dr):
            if b in bybody:
                need(cr[i][2]==b and cr[i][0]==ev,'prior DLC conflict');cc[i]=bybody[b]
        need(len(cc)==49,'DLC aliases');dchanges.append(cc);eds.append((lo,hi,ed))
    need(sum(map(len,changes.values()))==111,'base aliases')
    return orig,cur,changes,eds,dchanges,q['entries'],q['blocked']
def build(original,prior,dlc_original,dlc_prior,out,dlc_out):
    # Reuse the already verified resource writer, with only the audited batch preparation replaced.
    # No persistent change to RC11C; restore function even after exception.
    old=prev.prepare
    try:
        prev.prepare=prepare
        q=prev.build(original,prior,None,dlc_original,dlc_prior,out,dlc_out)
    finally:prev.prepare=old
    q.update(prior_keys=1142,new_base=47,new_dlc=9,total_static=1198,pending=506,base_physical_changes=111)
    return q
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=P);p.add_argument('dlc_original',type=P);p.add_argument('report',type=P)
    p.add_argument('--prior',type=P);p.add_argument('--dlc-prior',type=P);p.add_argument('--output',type=P);p.add_argument('--dlc-output',type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();need(not a.report.exists(),'new report')
    if a.prior:
        need(all((a.dlc_prior,a.output,a.dlc_output)),'build arguments')
        q=build(a.original,a.prior,a.dlc_original,a.dlc_prior,a.output,a.dlc_output)
    else:q=audit(a.original,a.dlc_original)[-1]
    with a.report.open('x') as f:json.dump(q,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in q.items() if k not in ('entries','blocks')},ensure_ascii=False,indent=2))
