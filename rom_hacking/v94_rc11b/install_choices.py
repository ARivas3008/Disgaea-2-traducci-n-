#!/usr/bin/env python3
"""RC11B: inline native choice records, preserving all branch bytes and existing banks.
Development candidate; menu selection and visual certification are separate.
"""
import argparse, collections, json, pathlib, struct, subprocess, sys, tempfile
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path[:0]=[str(RH/x) for x in ('v94_rc11a','v94_rc07','v94_rc10f','start_jp','v93_s01')]
import audit_choices as ch
import compact_event101 as compact
import merge_rc08 as m
import start_jp_tool as st
import apply_system as ds
ac=ch.ac
PRIOR="e65622ff846255c20bfd0c712e55fdafaabc469e38bb671bc5181d5d126fcb95"
def need(v,msg):
    if not v:raise ValueError(msg)
def read(p,o,n):
    with p.open('rb') as f:f.seek(o);return f.read(n)
def prepare(original,prior):
    need(ac.fsha(original)==ac.ISO and ac.fsha(prior)==PRIOR,"source pin")
    orig,_,_=ac.unpack_talks(original);cur,_,_=ac.unpack_talks(prior)
    rr={n:ac.records(t) for n,t in orig.items()};cr={n:ac.records(t) for n,t in cur.items()}
    master=ch.np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',ch.np.MASTER_BLOB)
    entries=[(s['id'],e) for s in master['narrative']['sections'] for e in s['entries']]
    lookup={(s,*e[:4]):e for s,e in entries}
    res,_,_=ch.fo.font(read(original,511639552,5012594));_,adv,enc=ch.ex.font_extra(res)
    labels={l for _,e in entries for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for _,e in entries for l in e[7].strip().splitlines() if (m:=ch.np.LABEL.match(l)))
    known={l for l,c in freq.items() if c>=2 and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    changes=collections.defaultdict(dict);report=[]
    for k in ch.KEYS:
        e=lookup[k];ev,o,b=rr[k[2]][int(k[3])]
        need((ev,o)==(int(k[1]),int(k[4],16)),"record key")
        rows=ch.np.native_rows(b);j=ch.np.jp_turns(e[6],labels);es=ch.np.es_turns(e[7],len(j),known)
        need([x[2] for x in rows]==[l for _,ls in j for l in ls],"Japanese rows")
        marks=[i+1 for i,(x,y) in enumerate(zip(rows,rows[1:])) if len(b[x[1]:y[0]])==2 and b[x[1]]==20]
        need(len(marks)==1,"choice boundary")
        ix=marks[0];n=b[rows[ix-1][1]+1];need(n>=2 and ix+n==len(rows),"choice count")
        need(all(b[x[1]:y[0]] in (b'',b'\x02') for x,y in zip(rows[:ix],rows[1:ix])),"prompt boundary")
        need(all(b[x[1]:y[0]].endswith(b'\x14') for x,y in zip(rows[ix:],rows[ix+1:])),"option separator")
        txt=[l for _,ls in es for l in ls];need(len(txt)>n,"Spanish choices")
        prompt=' '.join(txt[:-n]);opts=txt[-n:]
        need(not set(prompt+''.join(opts))&(ch.np.CONTROLS|{'＠'}),"dynamic control")
        yesno=n==2 and [x[2] for x in rows[ix:]]==['はい','いいえ'] and opts==['Sí','No']
        need(yesno or all(x[2].startswith(('・','→','←')) and y.startswith(x[2][0]) for x,y in zip(rows[ix:],opts)),"choice alignment")
        pg=ch.pl.paginate(prompt,340,101,adv,enc)
        need(len(pg)==1+sum(b[x[1]:y[0]]==b'\x02' for x,y in zip(rows[:ix],rows[1:ix])),"prompt page count")
        need(' '.join(l for p in pg for l in p)==prompt,"prompt text")
        pairs=[(rows[0][0],rows[ix-1][1],b'\x02'.join(b''.join(b'\x01'+enc(l)+b'\0' for l in p) for p in pg))]
        for (s,z,_),txt in zip(rows[ix:],opts):
            payload=b''.join(c.encode('cp932') if c in '・→←' else enc(c) for c in txt)
            need(len(payload)+1<=55 and sum(15 if c in '・→←' else adv(c) for c in txt)<=272,"option bounds")
            need(not any(c<32 for c in payload),"option control collision")
            pairs.append((s,z,b'\x01'+payload+b'\0'))
        pos=0;new=bytearray();rev=[]
        for s,z,pay in pairs:
            need(pos<=s<z<len(b),"span bounds")
            new.extend(b[pos:s]);rev.append((len(new),b[s:z],pay));new.extend(pay);pos=z
        new.extend(b[pos:]);new=bytes(new);restore=bytearray(new)
        for p,old,pay in reversed(rev):
            need(restore[p:p+len(pay)]==pay,"reverse payload");restore[p:p+len(pay)]=old
        need(restore==b,"branch bytes changed")
        hits=[(name,i) for name,rs in rr.items() for i,(v,o,t) in enumerate(rs) if t==b]
        need(bool(hits),"no original copies")
        for name,i in hits:
            need(cr[name][i][2]==b and i not in changes[name],"legacy record collision")
            changes[name][i]=new
        report.append(dict(key=list(k),options=n,physical_copies=len(hits),original_sha256=ac.sha(b),new_sha256=ac.sha(new),delta=len(new)-len(b)))
    need(len(report)==27 and sum(x['options'] for x in report)==87 and sum(map(len,changes.values()))==280,"inventory counts")
    return orig,cur,changes,report
def build(original,prior,out):
    need(not out.exists(),"new output")
    orig,cur,changes,report=prepare(original,prior)
    pack=bytearray(read(prior,508264448,3362798))
    sourcepack=read(original,508264448,3362798)
    sz=struct.unpack('<I',read(prior,52920,4))[0];start=read(prior,511639552,sz)
    raw=st.decode(start);a=st.assets(raw);expected={}
    for n,rs in changes.items():
        expected[n]=compact.fixed_member(cur[n],rs,[],len(orig[n]))
    for h in range(16,16+44*struct.unpack_from('<I',pack,12)[0],44):
        n=pack[h:h+32].split(b'\0')[0].decode()
        if n not in expected:continue
        o,z=struct.unpack_from('<II',sourcepack,h+32);oo,zz=struct.unpack_from('<II',pack,h+32)
        t=expected[n];need(o==oo and len(t)<=z,"member capacity")
        struct.pack_into('<I',pack,h+36,len(t));pack[o:o+z]=t.ljust(z,b'\0')
    t=expected['talk00.dat'];pad=(-(len(t)-len(a['talk00.dat'])))%16
    need(t.endswith(b'\0'*5),"last TALK padding")
    expected['talk00.dat']=t+bytes(pad)
    decoded=ds.rebuild(raw,{'talk00.dat':expected['talk00.dat']})
    ni=st.index(decoded);aa=st.assets(decoded)
    need(all(ni[n][0]%16==0 for n in ('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp')),"FontB alignment")
    need(all(aa[n]==a[n] for n in a if n!='talk00.dat'),"other START assets")
    with tempfile.TemporaryDirectory() as tmp:
        exe=P(tmp)/'compress'
        subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
        cs=ds.encode(start,decoded,exe)
    need(len(cs)<=5012594 and st.decode(cs)==decoded,"START extent")
    import shutil
    try:
        with prior.open('rb') as f,out.open('xb') as g:shutil.copyfileobj(f,g,4<<20)
        with out.open('r+b') as f:
            f.seek(508264448);f.write(pack)
            f.seek(511639552);f.write(cs.ljust(5012594,b'\0'))
            f.seek(52920);f.write(struct.pack('<I',len(cs))+struct.pack('>I',len(cs)))
        actual,ph,sh=ac.unpack_talks(out)
        need(m.eboot(out)==m.eboot(prior),"both banks changed")
        need(actual=={**cur,**expected},"TALK readback")
        count=0
        for n,t in cur.items():
            old=ac.records(t);new=ac.records(actual[n]);need(len(old)==len(new),"record count")
            for i,((ev,o,b),(v,oo,c)) in enumerate(zip(old,new)):
                need(ev==v,"event changed")
                if i in changes[n]:need(c==changes[n][i],"choice readback")
                elif n=='talk00.dat' and i==len(old)-1:need(c==b+bytes(pad),"padding")
                else:need(c==b,"prior record changed");count+=1
        return dict(iso_sha256=ac.fsha(out),elf_sha256=ac.sha(m.eboot(out)[1]),pack_sha256=ph,start_sha256=sh,unchanged_physical_records=count,changed_menu_copies=280,added_padding=pad,menus=report,static_total=1068,pending=636,runtime_certified=False,release_allowed=False)
    except BaseException:
        out.unlink(missing_ok=True);raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('original','prior','output'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();print(json.dumps(build(a.original,a.prior,a.output),indent=2))
