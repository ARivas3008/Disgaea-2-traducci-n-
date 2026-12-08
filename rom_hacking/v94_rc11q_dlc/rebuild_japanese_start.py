#!/usr/bin/env python3
"""RC11Q: original-Japanese DLC START reconstruction, diagnostic only.
No base ISO writes. No previous DLC files overwritten. No distribution approval.
Requires the pinned repository source, original JP EDAT directory, g++ and numpy.
"""
import argparse,collections,json,pathlib,re,shutil,struct,subprocess,sys,tempfile
P=pathlib.Path;HERE=P(__file__).resolve().parent;RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11d'))
import mass_reinsert as mass
ac=mass.ac;prev=mass.prev;np=mass.np;st=prev.st;ds=prev.ds
def need(ok,msg):
    if not ok:raise ValueError(msg)
def dynamic(b,e,index,adv,enc):
    rows=np.native_rows(b);gs=mass.groups(b,rows)
    jp=[l for l in e[6].strip().splitlines() if l and not l.endswith('：')]
    need([t for a,z,t in rows]==jp,'JP mismatch')
    es=e[7].strip().splitlines()
    need(es[0] in ('Toro / Juez presidente [inferido]:','Kuro / Juez presidente [inferido]:'),'speaker label')
    es=es[1:];q=[i for i,t in enumerate(es) if '＄' in t];need(len(q)==1,'crime marker line')
    cut=q[0]+1;head=es[:cut];tail=es[cut:]
    toro=index<1084;tier=(index-(1036 if toro else 1084))//4
    tier=0 if tier<2 else tier-1
    if tier<=2:
        n=3 if tier==0 else (2 if toro else 3) if tier==1 else 4
        parts=[head,tail[:-n],tail[-n:]]
    elif tier==3:parts=[head,tail[:1],tail[1:-3],tail[-3:]]
    else:parts=[head,tail[:3],tail[3:5],tail[5:]] if toro else [head,tail[:3],tail[3:5],tail[5:6],tail[6:]]
    need(len(parts)==len(gs),'native group count')
    spans=[];proof=[]
    profile={'＃':12,'＄':16,'§':4}
    def a(c):return 15*profile[c] if c in profile else adv(c)
    def en(t):return b''.join(c.encode('cp932') if c in profile else enc(c) for c in t)
    def sz(t):return len(en(t))+1+sum(2*(profile[c]-1) for c in t if c in profile)
    need([c for c in e[6] if c in mass.FIX|mass.DYN]==[c for c in e[7] if c in mass.FIX|mass.DYN],'record symbol order')
    for g,ls in zip(gs,parts):
        t=' '.join(ls);need(bool(t),'empty group')
        syms=[c for _,_,u in g for c in u if c in mass.FIX|mass.DYN]
        need(syms==[c for c in t if c in mass.FIX|mass.DYN],'group symbol order')
        t=re.sub(r'\[(['+re.escape(''.join(sorted(mass.FIX)))+r'])\]',r'\1',t)
        lines=[];line=''
        for w in t.split(' '):
            need(w and sum(map(a,w))<=340 and sz(w)<=101,'word bounds')
            candidate=(line+' ' if line else '')+w
            if sum(map(a,candidate))>340 or sz(candidate)>101:lines.append(line);line=w
            else:line=candidate
        lines.append(line);need(' '.join(lines)==t,'word preservation')
        pages=[lines[i:i+3] for i in range(0,len(lines),3)]
        aa,z=g[0][0],g[-1][1];need(b[z] in (2,3),'terminal')
        need(all(b[x:y]==b'\x01'+u.encode('cp932')+b'\0' for x,y,u in g),'native row bytes')
        payload=b'\x02'.join(b''.join(b'\x01'+en(l)+b'\0' for l in pg) for pg in pages)
        spans.append((aa,z,payload));proof.append(dict(pages=len(pages),source_pages=1+sum(b[x[1]:y[0]]==b'\x02' for x,y in zip(g,g[1:])),rows=len(lines),max_px=max(sum(map(a,l)) for l in lines),max_bytes=max(map(sz,lines)),symbols=''.join(syms)))
    return prev.replacement(b,spans),proof
def build(dlc,out,report):
    need(not out.exists() and not report.exists(),'new diagnostic outputs only')
    pb=(dlc/'PARAM.PBP').read_bytes();need(ac.sha(pb)==prev.ra.PBP,'PARAM pin')
    originals=[]
    for lo,hi,eh,sh in prev.ra.VARIANTS:
        ed=(dlc/f'DL_JP_{lo:02d}.EDAT').read_bytes()
        need(ac.sha(ed)==eh and ac.sha(st.get(ed))==sh,'original EDAT/START pin')
        need(all((dlc/f'DL_JP_{i:02d}.EDAT').read_bytes()==ed for i in range(lo,hi)),'original copies')
        originals.append((lo,hi,ed))
    need(len(originals)==5,'five variants')
    s0=st.get(originals[0][2]);source_assets=st.assets(st.decode(s0))
    res,_,_=prev.c.ch.fo.font(s0);res,adv0,enc0=prev.c.ch.ex.font_extra(res)
    fixed=mass.FIX|set('“”〈〉・→←ωξ〃Дж−♪＜＞')
    def adv(c):
        if c in fixed:
            a,b=c.encode('cp932');i=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,'fixed glyph')
            return 15
        return adv0(c)
    def enc(t):return b''.join(c.encode('cp932') if c in fixed else enc0(c) for c in t)
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    inv=np.pinned(RH/'v94_rc11g/NARRATIVE_INTEGRATION_INVENTORY.json','f75b28222ea2428262dbe8dcb820ee34c525a0d9')
    entries={(s['id'],*e[:4]):e for s in master['narrative']['sections'] for e in s['entries']}
    pending=[tuple(x['key']) for x in inv['entries'] if x['rc11g_state']=='pending_dlc']
    need(len(pending)==81,'pending DLC inventory')
    labels={l for e in entries.values() for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for e in entries.values() for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,c in freq.items() if c>=2 and not l.startswith('[') and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    rs=ac.records(source_assets['talk00.dat']);plans={};blocked=[]
    for k in pending:
        e=entries[k];idx=int(k[3]);ev,o,b=rs[idx];need((ev,o)==(int(k[1]),int(k[4],16)),'key identity')
        if k[0]=='DLC14':
            new,proof=dynamic(b,e,idx,adv,enc)
            plans[k]=(b,new,proof)
        else:
            try:
                j=np.jp_turns(e[6],labels);es=np.es_turns(e[7],len(j),known)
                spans,proof,_=mass.plan(b,e,j,es,np.native_rows(b),{},adv,enc)
                prev.replacement(b,spans)
                blocked.append(dict(key=list(k),reason='unexpected static candidate: requires separate review'))
            except (ValueError,KeyError,IndexError,UnicodeError) as ex:blocked.append(dict(key=list(k),reason=str(ex)))
    need(len(plans)==48 and len(blocked)==33,'batch counts')
    digest=ac.sha('\n'.join('|'.join(k)+'|'+ac.sha(b)+'|'+ac.sha(new) for k,(b,new,proof) in plans.items()).encode())
    need(digest=='1612892aef82c81c0d42696e443e320e9d9d122f841093af3eb2a51bc381d69c','target digest')
    qv=[];out.mkdir()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            exe=P(tmp)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
            for lo,hi,ed in originals:
                s=st.get(ed);raw=st.decode(s);a=st.assets(raw);ix=st.index(raw);t=a['talk00.dat'];rs=ac.records(t)
                need(len(rs)==1965 and len(a)==21 and all(a[n]==source_assets[n] for n in res),'variant original resources')
                ch={}
                for k,(old,new,proof) in plans.items():
                    hits=[i for i,(ev,o,b) in enumerate(rs) if (ev,b)==(int(k[1]),old)]
                    need(len(hits)==1 and hits[0] not in ch,'unique physical match');ch[hits[0]]=new
                nt=prev.c.compact.fixed_member(t,ch,[],len(t)+sum(max(0,len(v)-len(rs[i][2])) for i,v in ch.items()))
                pad=(-(ix['fontB.fnt'][0]+len(nt)-len(t)))%16
                newraw=ds.rebuild(raw,{**res,'talk00.dat':nt+bytes(pad)})
                ar=st.assets(newraw);ni=st.index(newraw)
                need(ar=={**a,**res,'talk00.dat':nt+bytes(pad)},'resource readback')
                need(all(ni[n][0]%16==0 for n in res),'font alignment')
                nr=ac.records(ar['talk00.dat']);need(len(nr)==len(rs),'record count')
                for i,((ev,o,b),(ev2,o2,b2)) in enumerate(zip(rs,nr)):
                    need(ev==ev2 and b2==ch.get(i,b)+(bytes(pad) if i==len(rs)-1 else b''),'record readback')
                cs=ds.encode(s,newraw,exe);need(st.decode(cs)==newraw,'LZS roundtrip')
                newed=st.replace_start(ed,cs);need(st.replace_start(newed,s)==ed,'EDAT reversal')
                for i in range(lo,hi):
                    f=out/f'DL_JP_{i:02d}.EDAT';f.write_bytes(newed);need(f.read_bytes()==newed,'disk readback')
                qv.append(dict(first=lo,last_exclusive=hi,old_start_bytes=len(s),new_start_bytes=len(cs),old_talk_bytes=len(t),new_talk_bytes=len(ar['talk00.dat']),padding=pad,records=len(rs),changed_records=len(ch),untouched_records=len(rs)-len(ch)-int(pad>0),other_assets=len(a)-len(res)-1,source_edat_sha256=ac.sha(ed),target_edat_sha256=ac.sha(newed),target_start_sha256=ac.sha(cs),target_talk_sha256=ac.sha(ar['talk00.dat']),roundtrip=True))
                print(json.dumps(qv[-1]),flush=True)
        (out/'PARAM.PBP').write_bytes(pb)
        q=dict(version='RC11Q',source='Japanese original DLC only',diagnostic=True,plans_sha256=digest,variants=qv,blocked=blocked,entries=[dict(key=list(k),source_sha256=ac.sha(b),target_sha256=ac.sha(new),groups=proof) for k,(b,new,proof) in plans.items()],base_iso_modified=False,cumulative=False,runtime_certified=False,release_allowed=False)
        with report.open('x',encoding='utf-8') as f:json.dump(q,f,ensure_ascii=False,indent=2);f.write('\n')
        return q
    except BaseException:
        shutil.rmtree(out);raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('original_dlc','output','report'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True);a=p.parse_args()
    build(a.original_dlc,a.output,a.report)
