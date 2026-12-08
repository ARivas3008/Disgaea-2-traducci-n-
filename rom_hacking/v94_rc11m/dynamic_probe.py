#!/usr/bin/env python3
"""RC11M: reversible, original-only dynamic-dialogue diagnostic.
Reservation profiles are hypotheses, not validated game limits. No release output.
"""
import argparse, collections, hashlib, json, pathlib, struct, sys
P=pathlib.Path; HERE=P(__file__).resolve().parent; RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11j'))
import audit_dialogues as j
ac=j.ac; np=j.np; mass=j.mass; prev=j.prev; need=j.need
DYN={'＃','＄','§'}
INDICES={907,*range(1032,1056),*range(1080,1104),*range(1128,1152)}
PROFILES={'small':{'＃':8,'＄':12,'§':3},'medium':{'＃':12,'＄':16,'§':4},'large':{'＃':16,'＄':20,'§':5}}

def cuts(i):
    if i==907:return []
    if i>=1080:
        tier=max(0,((i-1080)%48)//4-1)
        return [['¡Los antecedentes penales'],['¡Bravo,'],[['¡Ya eres','¡Ya son']],['¡Con esto,'],['¡Viva el excelentísimo']][tier]
    tier=max(0,(i-1032)//4-1); variant=(i-1032)//2 if i<1040 else (i-1032)%4
    start=['¡Cometer delitos' if tier<3 else '¡C-cometer delitos'] if tier<4 else ['Es un honor recibir']
    middle=[[],['Vaya, me parece','Bueno, no nos'],['Vaya, parece que','Bueno, las'],['Vaya, me parece','¡Y encima','Ya no entiendo']][variant]
    if tier==4:
        middle=[[],['Parece que no'],['Como parece que'],['Aunque su entrada']][variant]
    tail=[['Este Tribunal Demoníaco,','te concede a ti,' if variant<2 else 'concede al acusado','¡Los antecedentes penales','¡Caso resuelto'],['Vaya, sí que','...Por tanto,','te concede a ti,' if variant<2 else 'concede al acusado','¡Bravo,'],['Que se nos','Así pues,','te concede a ti,' if variant<2 else 'concede al acusado','¡Ya eres' if variant<2 else '¡Ya son','¡Y así llegamos'],['Uf... Qué nervios','No, de verdad','...Por tanto,','te concede a ti,' if variant<2 else 'concede al acusado','¡Con esto,'],['A-así pues,','rogamos a su señoría','¡Viva el excelentísimo','B-bien,']][tier]
    return start+middle+tail

def split(text,markers):
    out=[];p=0
    for m in markers:
        # Alternatives are used only for singular/plural unvoiced verdict.
        if isinstance(m,list):
            hits=[x for x in m if ' '+x in text]
            need(len(hits)==1,'alternative cut');m=hits[0]
        need(text.count(' '+m)==1,'unique cut: '+m)
        i=text.index(' '+m);need(i>p,'ordered cut');out.append(text[p:i]);p=i+1
    out.append(text[p:]);need(' '.join(out)==text,'text loss');return out

def compile_record(b,entry,markers,profile,adv0,enc0):
    rows=np.native_rows(b);gs=mass.groups(b,rows)
    jp=[l for l in entry[6].strip().splitlines() if l and not l.endswith('：')]
    need([t for a,z,t in rows]==jp,'exact JP rows')
    text=entry[7].strip();need('\n' not in text,'single ES paragraph')
    parts=split(text,markers);need(len(parts)==len(gs),'group count')
    enc=lambda t:b''.join(c.encode('cp932') if c in DYN else enc0(c) for c in t)
    def adv(c):return 15*profile[c] if c in DYN else adv0(c)
    def size(t):return len(enc(t))+1+sum(2*(profile[c]-1) for c in t if c in DYN)
    def width(t):return sum(map(adv,t))
    spans=[];proof=[];oldtokens=[];newtokens=[]
    for g,t in zip(gs,parts):
        a,z=g[0][0],g[-1][1];need(z<len(b) and b[z] in (2,3),'terminal')
        for x,y,u in g:need(b[x:y]==b'\x01'+u.encode('cp932')+b'\0','native row bytes')
        seq=[c for _,_,u in g for c in u if c in DYN];ns=[c for c in t if c in DYN];need(seq==ns,'group marker sequence')
        oldtokens.extend(seq);newtokens.extend(ns)
        lines=[];line=''
        for w in t.split(' '):
            need(w and width(w)<=340 and size(w)<=101,'reservation word bounds')
            n=(line+' ' if line else '')+w
            if width(n)>340 or size(n)>101:lines.append(line);line=w
            else:line=n
        lines.append(line);need(' '.join(lines)==t,'word loss')
        pages=[lines[i:i+3] for i in range(0,len(lines),3)]
        payload=b'\x02'.join(b''.join(b'\x01'+enc(l)+b'\0' for l in pg) for pg in pages)
        # Verify CP932 marker bytes occur exactly at their expected encoded positions.
        for pg in pages:
            for l in pg:
                p=0;raw=enc(l)
                for c in l:
                    cb=enc(c);need(raw[p:p+len(cb)]==cb,'encoded roundtrip')
                    if c in DYN:need(cb==c.encode('cp932'),'marker bytes')
                    p+=len(cb)
                need(p==len(raw),'encoded row length')
        spans.append((a,z,payload));proof.append(dict(source_pages=1+sum(b[x[1]:y[0]]==b'\x02' for x,y in zip(g,g[1:])),pages=len(pages),rows=len(lines),max_px=max(map(width,lines)),max_reserved_bytes=max(map(size,lines)),tokens=''.join(seq)))
    need(oldtokens==newtokens==[c for c in entry[6] if c in DYN]==[c for c in text if c in DYN],'record marker order')
    new=prev.replacement(b,spans)
    return new,proof,oldtokens

def audit(iso):
    need(ac.fsha(iso)==ac.ISO,'ISO hash');orig,ph,sh=ac.unpack_talks(iso)
    need(ph=='9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812' and sh=='16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18','resource hashes')
    rs=ac.records(orig['talk00.dat']);master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    entries={int(e[2]):(s['id'],e) for s in master['narrative']['sections'] if not s['id'].startswith('DLC') for e in s['entries'] if e[1]=='talk00.dat' and int(e[2]) in INDICES};need(set(entries)==INDICES,'scope')
    res,_,_=prev.c.ch.fo.font(prev.c.read(iso,511639552,5012594));_,adv,enc=prev.c.ch.ex.font_extra(res)
    results={};prepared={}
    for name,profile in PROFILES.items():
        out=[];changes={}
        for i,(section,e) in sorted(entries.items()):
            v,o,b=rs[i];need((v,o)==(int(e[0]),int(e[3],16)),'record identity')
            marks=cuts(i)
            if i>=1080 and isinstance(marks[0],str) and marks[0]=='¡Ya eres':marks=[marks]
            q=dict(key=[section,*e[:4]],source_sha256=ac.sha(b));out.append(q)
            try:
                new,proof,tokens=compile_record(b,e,marks,profile,adv,enc)
                changes[i]=new;q.update(state='prepared_dynamic_diagnostic',target_sha256=ac.sha(new),groups=proof,marker_count=len(tokens),delta=len(new)-len(b),page_change=any(g['pages']!=g['source_pages'] for g in proof))
            except (ValueError,KeyError,IndexError,UnicodeError) as ex:q.update(state='blocked',reason=str(ex))
        results[name]=dict(profile=profile,counts=dict(collections.Counter(x['state'] for x in out)),blocked=dict(collections.Counter(x['reason'] for x in out if x['state']=='blocked')),entries=out)
        prepared[name]=changes
    return results,prepared,orig
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=P);p.add_argument('report',type=P);a=p.parse_args()
    q,_,_=audit(a.original)
    with a.report.open('x',encoding='utf-8') as f:json.dump(dict(profiles=q,installed=0,runtime_certified=False,release_allowed=False),f,ensure_ascii=False,indent=2)
    for k,v in q.items():print(k,v['counts'],v['blocked'])
