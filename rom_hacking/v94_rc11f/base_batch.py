#!/usr/bin/env python3
"""RC11F base-only batch: reviewed cuts, demo templates and bounded native choices."""
import argparse,collections,json,pathlib,re,shutil,struct,subprocess,sys,tempfile
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path.insert(0,str(RH/'v94_rc11d'))
import mass_reinsert as mass
prev=mass.prev;ac=mass.ac;np=mass.np;st=mass.st;ds=prev.ds;need=mass.need
PRIOR="021ca3ad7e4f1ea78ea52c4dbde8be0828c339729378312f17cb7f611306aca5"
CUTS={
'2682011':{0:['¡¿Eh?!']},
'4600011':{4:['¡Te reto']},
'902':{0:['Le pregunté']},
'2681011':{0:['¿Qué tal?']},
'2680011':{0:['¡Ah!']},
'1416':{0:['¡¿T-tú','¿Hm...?','Ah, no','¿Dónde está'],1:['Tratándose']},
'2735001':{0:['«Aquí la sede']},
'2002661':{5:['Vamos, llévame']},
'1429':{1:['¡Quién habría','Me fastidia','Así que,']},
'2002671':{0:['Vaya, esto','Mmm.']},
'2731001':{0:['«Aquí la sede']},
'2736001':{0:['«¿Quién eres?']},
'2732001':{0:['«¡Aquí la sede']},
'4600051':{0:['¡Si seguimos'],4:['¡Hasta entonces']},
'2733001':{0:['«Aquí la sede']},
'1101':{5:['¡Aunque este','¡En guardia']},
'1706':{2:['Un sustituto']},
'408':{0:['Tenía ganas','Ah, y respecto','...¿Eh?','...¡¿Qué?!','¡De verdad','...Está bien','¡Ten fe']},
'2734001':{0:['«Sí, ¿diga?']},
'1409':{5:['¡No se lo perdonaré!','¡Les hace falta']},
'204':{2:['Me cuesta']},
'1208':{0:['(Hermano...','(Si os sucediera','(Pude soportar','(Sin vos,','(Mi hermano,','(¡Ahora le toca','(¡La voluntad','(¡Vengaremos']},
'1418':{6:['Muy bien.','Una buena matanza','Habéis elegido']},
'1424':{0:['¡¿Todavía','¡¿Eso significa'],8:['(¿Qué ha sido','(Y aquellos','(...)']}
}
MENU_IDS={'2002083','2002890','2003604','2003880'}
def prepare(original,prior):
    need(ac.fsha(original)==ac.ISO and ac.fsha(prior)==PRIOR,'ISO pins')
    orig,_,_=ac.unpack_talks(original);cur,_,_=ac.unpack_talks(prior)
    rr={n:ac.records(t) for n,t in orig.items()}
    inv=json.loads((RH/'v94_rc11e/NARRATIVE_INTEGRATION_INVENTORY.json').read_text())
    pending={tuple(x['key']) for x in inv['entries'] if x['rc11e_state']=='pending' and not x['key'][0].startswith('DLC')}
    need(len(pending)==413,'base pending count')
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    entries=[((s['id'],*e[:4]),e) for s in master['narrative']['sections'] for e in s['entries']]
    labels={l for _,e in entries for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for _,e in entries for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,cnt in freq.items() if cnt>=2 and not l.startswith('[') and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    res,_,_=prev.c.ch.fo.font(prev.c.read(original,511639552,5012594));_,a2,e2=prev.c.ch.ex.font_extra(res)
    def adv(x):
        if x in mass.FIX or x in '“”':
            a,b=x.encode('cp932');i=96+((a-0x81) if a<0xe0 else a-0xe0+31)*192+b-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,'glyph');return 15
        return a2(x)
    def enc(s):return b''.join(x.encode('cp932') if x in mass.FIX or x in '“”' else e2(x) for x in s)
    old={rr[k[2]][int(k[3])][2] for k,e in entries if not k[0].startswith('DLC') and k not in pending}
    bybody={};report=[]
    for k,e in entries:
        if k not in pending:continue
        ev,o,b=rr[k[2]][int(k[3])]
        need((ev,o)==(int(k[1]),int(k[4],16)),'record key')
        r=np.native_rows(b);j=np.jp_turns(e[6],labels);s=np.es_turns(e[7],len(j),known)
        meta={}
        if k[1] in CUTS:
            spans,proof,blanks=mass.plan(b,e,j,s,r,CUTS[k[1]],adv,enc)
            kind='reviewed_dialogue';meta=dict(groups=proof,blanks=blanks)
        elif 'Demo ' in e[7] and 'Prueba' in e[7]:
            jp=[l for _,ls in j for l in ls];ts=[l.strip() for l in e[7].strip().splitlines() if l.strip() and not l.endswith(':')]
            need(k[0]=='EXTRA' and 1451<=ev<=1486,'demo key')
            if len(r)==len(jp)+1:
                need(re.fullmatch('[０-９]{3}',r[1][2]) is not None,'native metadata');r=r[:1]+r[2:]
                meta['numeric_row_preserved']=True
            need([t for a,z,t in r]==jp and len(ts)==len(r),'demo row inventory')
            need(all(u=='テスト' and t=='Prueba' for (a,z,u),t in zip(r[3 if len(r)==12 else 2:],ts[3 if len(r)==12 else 2:])),'demo test rows')
            spans=[]
            for (a,z,u),t in zip(r,ts):
                need(sum(map(adv,t))<=340 and len(enc(t))+1<=101,'demo bounds')
                spans.append((a,z,b'\x01'+enc(t)+b'\0'))
            kind='internal_demo'
        elif k[1] in MENU_IDS:
            need(not set(e[6]+e[7])&mass.DYN,'dynamic')
            marks=[i+1 for i,(x,y) in enumerate(zip(r,r[1:])) if len(b[x[1]:y[0]])==2 and b[x[1]]==20]
            need(len(marks)==1,'choice boundary');ix=marks[0];n=b[r[ix-1][1]+1]
            need(n>=2 and ix+n==len(r) and [x[2] for x in r]==[l for _,ls in j for l in ls],'Japanese inventory')
            need(all(b[x[1]:y[0]] in (b'',b'\x02') for x,y in zip(r[:ix],r[1:ix])),'prompt gap')
            need(all(b[x[1]:y[0]].endswith(b'\x14') for x,y in zip(r[ix:],r[ix+1:])),'choice separator')
            ls=[l for l in e[7].strip().splitlines() if l.strip()]
            need(len(ls)==n+2 and ls[1]=='Interlocutor no identificado:' and ': ' in ls[0],'Spanish options')
            prompt=ls[0].split(': ',1)[1];opts=ls[2:]
            need(all(x[2].startswith(('・','→','←')) and t.startswith(x[2][0]) for x,t in zip(r[ix:],opts)) or (k[1] in ('2002083','2003604') and opts==['Por supuesto','Mejor no']),'choice alignment')
            pg=mass.layout_native(prompt,b,r[:ix],20,False,adv,enc)
            need(' '.join(l for p in pg for l in p)==prompt and len(pg)==1+sum(b[x[1]:y[0]]==b'\x02' for x,y in zip(r[:ix],r[1:ix])),'prompt text/pages')
            need(all(1<=len(p)<=3 and all(sum(map(adv,l))<=340 and len(enc(l))+1<=101 for l in p) for p in pg),'prompt layout')
            spans=[(r[0][0],r[ix-1][1],b'\x02'.join(b''.join(b'\x01'+enc(l)+b'\0' for l in p) for p in pg))]
            sizes=[];widths=[]
            for (a,z,u),t in zip(r[ix:],opts):
                pay=b''.join(c.encode('cp932') if c in '・→←' else enc(c) for c in t)
                width=sum(15 if c in '・→←' else adv(c) for c in t)
                need(len(pay)+1<=55 and width<=272 and not any(c<32 for c in pay),'choice capacity')
                spans.append((a,z,b'\x01'+pay+b'\0'));sizes.append(len(pay)+1);widths.append(width)
            kind='choice';meta=dict(options=n,option_bytes=sizes,option_widths=widths)
        else:continue
        need(b not in old and b not in bybody,'prior or competing identity')
        new=prev.replacement(b,spans);bybody[b]=new
        report.append(dict(key=list(k),kind=kind,original_sha256=ac.sha(b),new_sha256=ac.sha(new),spans=len(spans),**meta))
    need(collections.Counter(x['kind'] for x in report)=={'reviewed_dialogue':24,'internal_demo':26,'choice':4},'batch counts')
    changes=collections.defaultdict(dict)
    for n,rs in rr.items():
        cr=ac.records(cur[n])
        for i,(ev,o,b) in enumerate(rs):
            if b in bybody:
                need(cr[i][2]==b and cr[i][0]==ev,'prior physical conflict');changes[n][i]=bybody[b]
    need(sum(map(len,changes.values()))==112,'physical copies')
    return orig,cur,changes,report
def build(original,prior,out):
    need(not out.exists(),'new output')
    orig,cur,changes,report=prepare(original,prior)
    pack=bytearray(prev.c.read(prior,508264448,3362798));sourcepack=prev.c.read(original,508264448,3362798);expected={}
    for h in range(16,16+44*struct.unpack_from('<I',pack,12)[0],44):
        n=pack[h:h+32].split(b'\0')[0].decode()
        if n not in changes:continue
        o,z=struct.unpack_from('<II',sourcepack,h+32);oo,zz=struct.unpack_from('<II',pack,h+32)
        t=prev.c.compact.fixed_member(cur[n],changes[n],[],len(orig[n]));expected[n]=t
        need(o==oo and len(t)<=z,'member capacity')
        struct.pack_into('<I',pack,h+36,len(t));pack[o:o+z]=t.ljust(z,b'\0')
    sz=struct.unpack('<I',prev.c.read(prior,52920,4))[0];start=prev.c.read(prior,511639552,sz)
    with tempfile.TemporaryDirectory() as tmp:
        exe=P(tmp)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
        cs,t,pad=prev.rebuild_start(start,changes['talk00.dat'],len(orig['talk00.dat']),exe)
    expected['talk00.dat']=t;need(len(cs)<=5012594,'START capacity')
    try:
        with prior.open('rb') as f,out.open('xb') as g:shutil.copyfileobj(f,g,4<<20)
        with out.open('r+b') as f:
            f.seek(508264448);f.write(pack)
            f.seek(511639552);f.write(cs.ljust(5012594,b'\0'))
            f.seek(52920);f.write(struct.pack('<I',len(cs))+struct.pack('>I',len(cs)))
        actual,ph,sh=ac.unpack_talks(out);need(actual=={**cur,**expected},'TALK readback')
        need(prev.c.m.eboot(out)==prev.c.m.eboot(prior),'banks changed')
        count=0
        for n,t in cur.items():
            oldr=ac.records(t);newr=ac.records(actual[n]);need(len(oldr)==len(newr),'record count')
            for i,((ev,o,b),(v,oo,bb)) in enumerate(zip(oldr,newr)):
                need(ev==v and bb==(changes[n][i] if i in changes[n] else b+bytes(pad) if n=='talk00.dat' and i==len(oldr)-1 else b),'record preservation')
                if i not in changes[n] and not(n=='talk00.dat' and i==len(oldr)-1):count+=1
        return dict(iso_sha256=ac.fsha(out),elf_sha256=ac.sha(prev.c.m.eboot(out)[1]),pack_sha256=ph,start_sha256=sh,base_before=1171,base_new=54,base_total=1225,base_pending=359,dlc_unchanged=39,total_static=1264,base_physical_changes=112,unchanged_base_records=count,base_padding=pad,blocks=report,runtime_certified=False,release_allowed=False)
    except BaseException:
        out.unlink(missing_ok=True);raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('original','prior','output','report'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();need(not a.report.exists(),'new report')
    q=build(a.original,a.prior,a.output)
    with a.report.open('x') as f:json.dump(q,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in q.items() if k!='blocks'},ensure_ascii=False,indent=2))
