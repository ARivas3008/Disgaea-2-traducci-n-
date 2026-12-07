#!/usr/bin/env python3
"""RC11C: preserve native fixed symbols, never translate runtime-expansion markers."""
import argparse, collections, json, pathlib, re, shutil, struct, subprocess, sys, tempfile
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path[:0]=[str(RH/x) for x in ('v94_rc11b','v94_rc10h')]
import install_choices as c
import propagate_dlc_choices as pd
import rebuild_all as ra
ac=c.ac;st=c.st;ds=c.ds;need=c.need
np=c.ch.np
PRIOR="babfdfa47f66e77af63504041d605970103a3f5917fe358add8fd9b4037af97b"
DYN=set('＃＄＠§')
FIX=(np.CONTROLS|{'＠'})-DYN
FONT=pd.FONT
OVERLAYS={
('CM110','2002141','talk01_jp.dat','369','0x15DD4'),
('CM121','2002041','talk01_jp.dat','141','0xE455'),
('CM210','2002142','talk01_jp.dat','371','0x15EC7'),
('EXTRA','3014011','talk00.dat','1289','0x2851A'),
('CM521','503','talk05_jp.dat','924','0x2A696'),
('EXTRA','1216','talk12_jp.dat','950','0x2DB80')}
DLC_PINS=["732d8c2c26f2cc1cbf705c1d591d6698e6ef5881f0236ceba82c418a584c87cc","e546e7b794365e34a9d4e5e7b9c8a802dc690181567af0593904f7c355420f2b","73acda081db0317e6291804d7b0a2b6bdf66bd184eb1f10c3e37978d5564702a","ac927873a757355a9bc7d2c47a16230a5f1ac46d2b8a3a5b591af4ec8492e4bb","8550f88f5cb67d51ee09f72688bd7cb466020f5fb8f8e717d88db2fe542a29d2"]
def plan(b,e,labels,known,adv,enc):
    need(not set(e[6]+e[7])&DYN,"dynamic")
    rows=np.native_rows(b);j=np.jp_turns(e[6],labels);es=np.es_turns(e[7],len(j),known)
    need(len(j)==len(es),"turns")
    need([x[2] for x in rows]==[l for _,ls in j for l in ls],"inventory")
    def page(t):
        need(t and all(t.split(' ')) and not any(c in t for c in '\r\n\0') and not set(t)&DYN,"text")
        def fits(s):return sum(map(adv,s))<=340 and len(enc(s))+1<=101
        lines=[];line=''
        for word in t.split(' '):
            need(fits(word),"word bounds");candidate=line+' '+word if line else word
            if fits(candidate):line=candidate
            else:lines.append(line);line=word
        lines.append(line);need(' '.join(lines)==t,"word loss")
        return [lines[i:i+3] for i in range(0,len(lines),3)]
    p=0;plans=[];proof=[]
    for (_,ls),(_,txt) in zip(j,es):
        g=rows[p:p+len(ls)];p+=len(ls);need(bool(g) and bool(txt),"empty")
        groups=[[]]
        for i,r in enumerate(g):
            if i and b[g[i-1][1]:r[0]] not in (b'',b'\x02'):groups.append([])
            groups[-1].append(r)
        if len(groups)==1:ts=[' '.join(txt)]
        else:
            need(len(groups)==len(txt),"opaque");ts=txt
        for rr,tx in zip(groups,ts):
            s,z=rr[0][0],rr[-1][1]
            need(z<len(b) and b[z] in (2,3,9,10,11),"terminal")
            need(all(x[2].strip() for x in rr),"blank")
            need(all(b[x:y]==b'\x01'+t.encode('cp932')+b'\0' for x,y,t in rr),"native row bytes")
            need(b[s:z].count(b'\x01')==len(rr),"row count")
            syms=[c for row in rr for c in row[2] if c in FIX]
            need(syms==[c for c in tx if c in FIX],"symbol mismatch")
            # A bracketed single native symbol is an editorial marker, not two displayed brackets.
            clean=re.sub(r'\[(['+re.escape(''.join(sorted(FIX)))+r'])\]',r'\1',tx)
            pg=page(clean)
            if b[z] not in (2,3):need(len(pg)==1+sum(b[x[1]:y[0]]==b'\x02' for x,y in zip(rr,rr[1:])),"special pages")
            ov=b'\x02'.join(b''.join(b'\x01'+enc(l)+b'\0' for l in pp) for pp in pg)
            plans.append((s,z,ov));proof.append(dict(span=[s,z],terminal=b[z],symbols=syms,pages=len(pg),rows=sum(map(len,pg)),max_width=max(sum(map(adv,l)) for pp in pg for l in pp)))
    need(p==len(rows) and bool(plans),"row coverage")
    need(any(x['symbols'] for x in proof),"not fixed symbol block")
    return plans,proof
def replacement(b,spans):
    out=bytearray();pos=0;rev=[]
    for s,z,v in spans:
        need(pos<=s<z<len(b),"span bounds")
        out.extend(b[pos:s]);rev.append((len(out),b[s:z],v));out.extend(v);pos=z
    out.extend(b[pos:]);r=bytearray(out)
    for p,b0,v in reversed(rev):
        need(r[p:p+len(v)]==v,"reverse");r[p:p+len(v)]=b0
    need(r==b,"opaque bytes changed");return bytes(out)
def prepare(original,prior,qa,dlc_original,dlc_prior):
    need(ac.fsha(original)==ac.ISO and ac.fsha(prior)==PRIOR,"ISO pins")
    need(ac.fsha(qa)=="48a8ce3e87954e318a56701459658383ad817af1e1c07b5bd7027f046e0142f4","RC08 QA pin")
    old={tuple(x['key']) for x in json.loads(qa.read_text())['ledger'] if x['status']=='inserted_static'}|OVERLAYS|set(c.ch.KEYS)
    need(len(old)==1068,"prior key count")
    orig,_,_=ac.unpack_talks(original);cur,_,_=ac.unpack_talks(prior)
    rr={n:ac.records(t) for n,t in orig.items()}
    dos=[];dcs=[];eds=[]
    for (lo,hi,eh,sh),ph in zip(ra.VARIANTS,DLC_PINS):
        oe=(dlc_original/f'DL_JP_{lo:02d}.EDAT').read_bytes();pe=(dlc_prior/f'DL_JP_{lo:02d}.EDAT').read_bytes()
        need(ac.sha(oe)==eh and ac.sha(st.get(oe))==sh and ac.sha(pe)==ph,"DLC pins")
        for i in range(lo,hi):
            need((dlc_original/f'DL_JP_{i:02d}.EDAT').read_bytes()==oe and (dlc_prior/f'DL_JP_{i:02d}.EDAT').read_bytes()==pe,"DLC copies")
        dos.append(ac.records(st.assets(st.decode(st.get(oe)))['talk00.dat']))
        dcs.append(ac.records(st.assets(st.decode(st.get(pe)))['talk00.dat']))
        eds.append((lo,hi,pe))
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    entries=[((s['id'],*e[:4]),e) for s in master['narrative']['sections'] for e in s['entries']]
    labels={l for _,e in entries for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for _,e in entries for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,cnt in freq.items() if cnt>=2 and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    res,_,_=c.ch.fo.font(c.read(original,511639552,5012594));_,a2,e2=c.ch.ex.font_extra(res)
    def adv(x):
        if x in FIX:
            xx,yy=x.encode('cp932');i=96+((xx-0x81) if xx<0xe0 else xx-0xe0+31)*192+yy-0x40
            need(struct.unpack_from('<H',res['fontB.fnt'],2*i)[0]!=0,"fixed glyph absent")
            return 15
        return a2(x)
    def enc(s):return b''.join(x.encode('cp932') if x in FIX else e2(x) for x in s)
    bybody={};report=[];blocked=collections.Counter()
    for k,e in entries:
        if k in old:continue
        try:
            source=dos[0] if k[0].startswith('DLC') else rr[k[2]]
            ev,o,b=source[int(k[3])]
            need((ev,o)==(int(k[1]),int(k[4],16)),"key")
            spans,proof=plan(b,e,labels,known,adv,enc);new=replacement(b,spans)
        except (ValueError,KeyError,IndexError,UnicodeError) as ex:blocked[str(ex)]+=1;continue
        need(b not in bybody or bybody[b]==new,"conflicting body")
        bybody[b]=new;report.append(dict(key=list(k),original_sha256=ac.sha(b),new_sha256=ac.sha(new),groups=proof))
    need(len(report)==74 and sum(x['key'][0].startswith('DLC') for x in report)==4 and len(bybody)==74,"candidate inventory")
    changes=collections.defaultdict(dict);dchanges=[]
    for n,rs in rr.items():
        oldr=ac.records(cur[n])
        for i,(ev,o,b) in enumerate(rs):
            if b in bybody:
                need(oldr[i][2]==b and oldr[i][0]==ev,"prior base record conflict");changes[n][i]=bybody[b]
    for dr,cr in zip(dos,dcs):
        cc={}
        for i,(ev,o,b) in enumerate(dr):
            if b in bybody:
                need(cr[i][2]==b and cr[i][0]==ev,"prior DLC record conflict");cc[i]=bybody[b]
        need(len(cc)==34,"DLC copies");dchanges.append(cc)
    need(sum(map(len,changes.values()))==358,"base copies")
    return orig,cur,changes,eds,dchanges,report,dict(blocked)
def rebuild_start(s,changes,capacity,exe):
    raw=st.decode(s);a=st.assets(raw);ix=st.index(raw);t=a['talk00.dat']
    need(t.endswith(b'\0'*5),"padding")
    new=c.compact.fixed_member(t,changes,[],capacity)
    pad=(-(ix[FONT[0]][0]+len(new)-len(t)))%16
    decoded=ds.rebuild(raw,{'talk00.dat':new+bytes(pad)})
    aa=st.assets(decoded);ni=st.index(decoded)
    need(all(ni[n][0]%16==0 for n in FONT),"FontB alignment")
    need(all(aa[n]==a[n] for n in a if n!='talk00.dat'),"non-TALK assets")
    oldr=ac.records(t);newr=ac.records(aa['talk00.dat']);need(len(oldr)==len(newr),"record count")
    for i,((ev,o,b),(v,oo,bb)) in enumerate(zip(oldr,newr)):
        need(ev==v and bb==(changes[i] if i in changes else b+bytes(pad) if i==len(oldr)-1 else b),"prior record changed")
    cs=ds.encode(s,decoded,exe);need(st.decode(cs)==decoded,"roundtrip")
    return cs,aa['talk00.dat'],pad
def build(original,prior,qa,dlc_original,dlc_prior,out,dlc_out):
    need(not out.exists() and not dlc_out.exists(),"new outputs")
    orig,cur,changes,eds,dchanges,report,blocked=prepare(original,prior,qa,dlc_original,dlc_prior)
    pack=bytearray(c.read(prior,508264448,3362798));sourcepack=c.read(original,508264448,3362798);expected={}
    for h in range(16,16+44*struct.unpack_from('<I',pack,12)[0],44):
        n=pack[h:h+32].split(b'\0')[0].decode()
        if n not in changes:continue
        o,z=struct.unpack_from('<II',sourcepack,h+32);oo,zz=struct.unpack_from('<II',pack,h+32)
        t=c.compact.fixed_member(cur[n],changes[n],[],len(orig[n]));expected[n]=t
        need(o==oo and len(t)<=z,"member capacity")
        struct.pack_into('<I',pack,h+36,len(t));pack[o:o+z]=t.ljust(z,b'\0')
    sz=struct.unpack('<I',c.read(prior,52920,4))[0];start=c.read(prior,511639552,sz)
    with tempfile.TemporaryDirectory() as tmp:
        exe=P(tmp)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
        cs,t,pad=rebuild_start(start,changes['talk00.dat'],len(orig['talk00.dat']),exe)
        expected['talk00.dat']=t;need(len(cs)<=5012594,"START capacity")
        try:
            with prior.open('rb') as f,out.open('xb') as g:shutil.copyfileobj(f,g,4<<20)
            with out.open('r+b') as f:
                f.seek(508264448);f.write(pack)
                f.seek(511639552);f.write(cs.ljust(5012594,b'\0'))
                f.seek(52920);f.write(struct.pack('<I',len(cs))+struct.pack('>I',len(cs)))
            actual,ph,sh=ac.unpack_talks(out);need(actual=={**cur,**expected},"TALK readback")
            need(c.m.eboot(out)==c.m.eboot(prior),"banks changed")
            count=0
            for n,t in cur.items():
                oldr=ac.records(t);newr=ac.records(actual[n]);need(len(oldr)==len(newr),"record count")
                for i,((ev,o,b),(v,oo,bb)) in enumerate(zip(oldr,newr)):
                    need(ev==v and bb==(changes[n][i] if i in changes[n] else b+bytes(pad) if n=='talk00.dat' and i==len(oldr)-1 else b),"record preservation")
                    if i not in changes[n] and not(n=='talk00.dat' and i==len(oldr)-1):count+=1
            dlc_out.mkdir();pb=(dlc_prior/'PARAM.PBP').read_bytes();need(ac.sha(pb)==ra.PBP,"PBP pin");(dlc_out/'PARAM.PBP').write_bytes(pb)
            dq=[]
            for (lo,hi,ed),ch in zip(eds,dchanges):
                s=st.get(ed);t=st.assets(st.decode(s))['talk00.dat']
                cs2,_,pad2=rebuild_start(s,ch,len(t)+16384,exe)
                newed=st.replace_start(ed,cs2);need(st.replace_start(newed,s)==ed,"EDAT reverse")
                for i in range(lo,hi):(dlc_out/f'DL_JP_{i:02d}.EDAT').write_bytes(newed)
                dq.append(dict(range=[lo,hi],edat_sha256=ac.sha(newed),start_sha256=ac.sha(cs2),physical_changes=len(ch),padding=pad2))
                print(json.dumps(dq[-1]),flush=True)
            return dict(iso_sha256=ac.fsha(out),elf_sha256=ac.sha(c.m.eboot(out)[1]),pack_sha256=ph,start_sha256=sh,prior_keys=1068,new_base=70,new_dlc=4,total_static=1142,pending=562,base_physical_changes=358,unchanged_base_records=count,base_padding=pad,dlc_variants=dq,blocks=report,blocked=blocked,runtime_certified=False,release_allowed=False)
        except BaseException:
            out.unlink(missing_ok=True)
            if dlc_out.exists():shutil.rmtree(dlc_out)
            raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('original','prior','qa','dlc_original','dlc_prior','output','dlc_output'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();print(json.dumps(build(a.original,a.prior,a.qa,a.dlc_original,a.dlc_prior,a.output,a.dlc_output),indent=2))
