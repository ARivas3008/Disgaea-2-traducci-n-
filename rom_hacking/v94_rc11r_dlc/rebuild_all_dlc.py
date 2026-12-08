#!/usr/bin/env python3
"""RC11R: compile all 120 DLC narrative records from original Japanese EDATs.
Local diagnostic only; do not distribute generated EDAT files.
This does not merge the shared base-game TALK records from RC11O.
"""
import argparse,collections,difflib,hashlib,json,pathlib,shutil,struct,subprocess,sys,tempfile
P=pathlib.Path;HERE=P(__file__).resolve().parent;RH=HERE.parent
sys.path[:0]=[str(RH/'v94_rc11q_dlc'),str(RH/'v94_rc11n'),str(RH/'v94_rc11d')]
import rebuild_japanese_start as q
import replay as rn
mass=q.mass;ac=q.ac;prev=q.prev;np=q.np;st=q.st;ds=q.ds
need=q.need

def compile_static(k,e,b,cuts,labels,known,adv,enc):
    r=np.native_rows(b);j=np.jp_turns(e[6],labels);s=np.es_turns(e[7],len(j),known)
    jp=[l for _,ls in j for l in ls];om=[];rr=[];i=0
    for x in r:
        if i<len(jp) and x[2]==jp[i]:rr.append(x);i+=1
        elif not x[2].strip():om.append(x)
        else:raise ValueError('unmatched native row: '+str(k))
    need(i==len(jp),'row alignment')
    idx=int(k[3])
    if idx==1643:
        need(s[17][1][-1]=='Pleinair: ................................','silent turn')
        s.insert(18,['Pleinair',[s[17][1].pop().split(': ',1)[1]]])
    cs=cuts.get(idx,{})
    try:sp,proof,_=mass.plan(b,e,j,s,rr,cs,adv,enc);route='standard'
    except (ValueError,AssertionError):sp,proof,_=rn.mixed_plan(b,e,j,s,rr,cs,adv,enc);route='mixed'
    need(not any(a<z0 and z>a0 for a,z,_ in sp for a0,z0,_ in om),'omitted blank overlap')
    rn.whole_page_checks(b,r,sp)
    return rn.replace_rev(b,sp),proof,route

def build(dlc,out,report):
    need(__debug__ and not out.exists() and not report.exists(),'new local outputs, assertions enabled')
    pb=(dlc/'PARAM.PBP').read_bytes();need(ac.sha(pb)==prev.ra.PBP,'PARAM pin')
    originals=[]
    for lo,hi,eh,sh in prev.ra.VARIANTS:
        ed=(dlc/f'DL_JP_{lo:02d}.EDAT').read_bytes()
        need(ac.sha(ed)==eh and ac.sha(st.get(ed))==sh,'original pins')
        need(all((dlc/f'DL_JP_{i:02d}.EDAT').read_bytes()==ed for i in range(lo,hi)),'original copies')
        originals.append((lo,hi,ed))
    need(len(originals)==5,'variant count')
    s0=st.get(originals[0][2]);source_assets=st.assets(st.decode(s0))
    res,_,_=prev.c.ch.fo.font(s0);res,adv0,enc0=prev.c.ch.ex.font_extra(res)
    fixed=mass.FIX|set('“”〈〉・→←ωξ〃Дж−♪＜＞')
    def adv(c):
        if c in fixed:
            a,b=c.encode('cp932');i=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,'fixed glyph');return 15
        return adv0(c)
    def enc(t):return b''.join(c.encode('cp932') if c in fixed else enc0(c) for c in t)
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    inv=np.pinned(RH/'v94_rc11g/NARRATIVE_INTEGRATION_INVENTORY.json','f75b28222ea2428262dbe8dcb820ee34c525a0d9')
    entries={(s['id'],*e[:4]):e for s in master['narrative']['sections'] for e in s['entries']}
    keys=[tuple(x['key']) for x in inv['entries'] if x['key'][0].startswith('DLC')]
    need(len(keys)==len(set(keys))==120,'DLC inventory')
    labels={l for e in entries.values() for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for e in entries.values() for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,c in freq.items() if c>=2 and not l.startswith('[') and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    need(len(known)==230,'speaker inventory')
    cuts={int(k):{int(i):v for i,v in rows.items()} for k,rows in np.pinned(HERE/'REVIEWED_CUTS.json','536274df74fa527865d56a9a3d351456c5e30149').items()}
    need(len(cuts)==38 and sum(len(v) for x in cuts.values() for v in x.values())==155,'reviewed cuts')
    rs=ac.records(source_assets['talk00.dat']);plans={};routes=collections.Counter()
    for k in keys:
        idx=int(k[3]);ev,o,b=rs[idx];need((ev,o)==(int(k[1]),int(k[4],16)),'key identity')
        if k[0]=='DLC14':new,proof=q.dynamic(b,entries[k],idx,adv,enc);route='dynamic'
        else:new,proof,route=compile_static(k,entries[k],b,cuts,labels,known,adv,enc)
        need(new!=b,'unchanged target');plans[k]=(b,new,proof);routes[route]+=1
    digest=ac.sha('\n'.join('|'.join(k)+'|'+ac.sha(v[0])+'|'+ac.sha(v[1]) for k,v in sorted(plans.items())).encode())
    need(digest=='127fef04730aae233b71d53baa9c3056f9895337fc9c74d136369d5a5a277c1f','120 target digest')
    need(routes=={'dynamic':48,'standard':56,'mixed':16},'compiler routes')
    variants=[];out.mkdir()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            exe=P(tmp)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
            for lo,hi,ed in originals:
                s=st.get(ed);raw=st.decode(s);a=st.assets(raw);ix=st.index(raw);t=a['talk00.dat'];rs=ac.records(t)
                need(len(rs)==1965 and len(a)==21 and all(a[n]==source_assets[n] for n in res),'original assets')
                ch={};special=[]
                for k,(b,new,proof) in plans.items():
                    hit=[i for i,(ev,o,body) in enumerate(rs) if (ev,body)==(int(k[1]),b)]
                    if len(hit)==1:i=hit[0];target=new
                    else:
                        i=int(k[3]);ev,o,body=rs[i]
                        need(not hit and lo>=9 and i in (1651,1653) and ev==int(k[1]) and body==b[:28]+bytes.fromhex('099b08')+b[28:],'variant command')
                        target,_,_=compile_static(k,entries[k],body,cuts,labels,known,adv,enc)
                        diff=[(a,z,c,d,target[c:d].hex()) for tag,a,z,c,d in difflib.SequenceMatcher(None,new,target,autojunk=False).get_opcodes() if tag!='equal']
                        need(len(diff)==1 and diff[0][0]==diff[0][1] and diff[0][-1]=='099b08','preserve variant command')
                        special.append([i,ac.sha(body),ac.sha(target),diff[0][0]])
                    need(i not in ch,'record collision');ch[i]=target
                need(len(ch)==120,'variant coverage')
                nt=prev.c.compact.fixed_member(t,ch,[],len(t)+sum(max(0,len(v)-len(rs[i][2])) for i,v in ch.items()))
                pad=(-(ix['fontB.fnt'][0]+len(nt)-len(t)))%16
                nr=ds.rebuild(raw,{**res,'talk00.dat':nt+bytes(pad)})
                ar=st.assets(nr);ni=st.index(nr)
                need(ar=={**a,**res,'talk00.dat':nt+bytes(pad)} and all(ni[n][0]%16==0 for n in res),'resource verification')
                rr=ac.records(ar['talk00.dat']);need(len(rr)==len(rs)==1965,'record count')
                need(all(v==ev and bb==ch.get(i,b)+(bytes(pad) if i==len(rs)-1 else b'') for i,((ev,o,b),(v,oo,bb)) in enumerate(zip(rs,rr))),'record readback')
                cs=ds.encode(s,nr,exe);need(st.decode(cs)==nr,'LZS roundtrip')
                newed=st.replace_start(ed,cs);need(st.replace_start(newed,s)==ed,'EDAT inverse')
                for i in range(lo,hi):
                    f=out/f'DL_JP_{i:02d}.EDAT';f.write_bytes(newed);need(f.read_bytes()==newed,'EDAT disk readback')
                variants.append(dict(first=lo,last_exclusive=hi,source_edat_sha256=ac.sha(ed),edat_sha256=ac.sha(newed),start_sha256=ac.sha(cs),decoded_sha256=ac.sha(nr),talk_sha256=ac.sha(ar['talk00.dat']),original_start_bytes=len(s),start_bytes=len(cs),original_talk_bytes=len(t),talk_bytes=len(ar['talk00.dat']),records=len(rs),changed=len(ch),untouched=len(rs)-len(ch)-int(pad>0),pad=pad,other_assets=len(a)-len(res)-1,variant_commands=special))
        (out/'PARAM.PBP').write_bytes(pb)
        result=dict(version='RC11R',keys=120,edats=18,plans_sha256=digest,routes=dict(routes),variants=variants,entries=[dict(key=k,source_sha256=ac.sha(b),target_sha256=ac.sha(v)) for k,(b,v,proof) in sorted(plans.items())],base_iso_modified=False,shared_base_overlay_merged=False,runtime_certified=False,release_allowed=False)
        with report.open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
        return result
    except BaseException:
        shutil.rmtree(out);raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('original_dlc','output','report'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();build(a.original_dlc,a.output,a.report)
