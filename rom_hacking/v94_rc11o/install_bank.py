#!/usr/bin/env python3
"""RC11O: cumulative diagnostic using a relocated copy of the legacy row bank.
Requires exact RC11G, original, and local payload JSON replayed from the pinned source.
No DLC input or output. Runtime certification is deliberately separate.
"""
import argparse,collections,hashlib,json,pathlib,re,shutil,struct,subprocess,sys,tempfile
P=pathlib.Path
HERE=P(__file__).resolve().parent;RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11d'))
import mass_reinsert as mass
ac=mass.ac;prev=mass.prev
ORIGINAL='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
PRIOR='02e43177b5431f80996fc066eeb7df197164a2de60ab6e46abe5e825a7b12058'
OLD_ELF='ded73a6f3dfac3f8e3ac869907dda77c01f7f8cc1ca7a7b4890b606ea03ab868'
PAYLOADS='fed7d90541b238f951a66823d2623ec61f704eb53ef20c6bca8bc83e9958d0d4'
BANK0=0x1c0000;COUNT0=3776;BANK1=0x240000;ROW=128
COUNT_SITE=1611756;BASE_SITE=1612508
def need(ok,msg):
    if not ok:raise ValueError(msg)
def replace_spans(body,spans):
    out=bytearray();p=0;rev=[]
    for a,z,v in spans:
        need(p<=a<z<=len(body),'span bounds')
        out.extend(body[p:a]);rev.append((len(out),body[a:z],v));out.extend(v);p=z
    out.extend(body[p:]);restored=bytearray(out)
    for p,b,v in reversed(rev):
        need(restored[p:p+len(v)]==v,'reverse readback');restored[p:p+len(v)]=b
    need(restored==body,'opaque preservation')
    return bytes(out)
def load_payloads(original,path):
    need(ac.fsha(path)==PAYLOADS,'local replay payload digest')
    data=json.loads(path.read_text());orig,_,_=ac.unpack_talks(original);rr={n:ac.records(t) for n,t in orig.items()}
    inventory=json.loads((RH/'v94_rc11g/NARRATIVE_INTEGRATION_INVENTORY.json').read_text())
    pending={tuple(x['key']) for x in inventory['entries'] if x['rc11g_state'] in ('pending_base','deferred_capacity')}
    plans={}
    for v in data:
        b=bytes.fromhex(v['body']);t=bytes.fromhex(v['target']);spans=[(a,z,bytes.fromhex(p)) for a,z,p in v['spans']]
        need(b not in plans and replace_spans(b,spans)==t,'local target')
        keys=[tuple(k) for k in v['keys']];copies=[tuple(c) for c in v['copies']]
        need(all(k in pending and rr[k[2]][int(k[3])]==(int(k[1]),int(k[4],16),b) for k in keys),'key identity')
        need(copies==[(n,i,e) for n,rs in rr.items() for i,(e,o,r) in enumerate(rs) if r==b],'physical alias inventory')
        plans[b]=dict(target=t,spans=spans,kind=v['kind'],keys=keys,copies=copies)
    keys=[k for v in plans.values() for k in v['keys']]
    need(len(keys)==len(set(keys))==294 and set(keys)==pending and len(plans)==290 and sum(len(v['copies']) for v in plans.values())==1008,'complete pending inventory')
    return orig,rr,plans
def bank_plans(original,elf,plans,hybrid):
    need(ac.sha(elf)==OLD_ELF,'prior ELF')
    rows=[elf[BANK0+ROW*i:BANK0+ROW*(i+1)] for i in range(COUNT0)]
    need(ac.sha(b''.join(rows))=='3a3a231073400004ea5faff37f0bdd0e82d189714835561d37a994b67f558889','old bank digest')
    need(all(r[:3]==b'\x01\x7f\x1d' and r[3:].find(b'\0')>=0 for r in rows),'old bank row')
    ids={v:i for i,v in enumerate(rows)}
    table=prev.c.compact.HOOK_EXTRA[-128:]
    inverse={table[c]:c for c in range(32,127) if table[c]}
    res,_,_=prev.c.ch.fo.font(prev.c.read(original,511639552,5012594))
    _,_,enc=prev.c.ch.ex.font_extra(res)
    need(len(inverse)==90 and all(enc(chr(c))==bytes((0xf0,t)) for t,c in inverse.items()),'native ASCII table')
    def compact_row(row):
        raw=row[1:-1]
        if len(raw)%2 or not all(raw[i]==0xf0 and raw[i+1]>=0x40 for i in range(0,len(raw),2)):return None
        c=bytearray()
        for i in range(0,len(raw),2):
            t=raw[i+1];c.extend(bytes((inverse[t],)) if t in inverse else bytes((0xf0,t)))
        need(len(raw)+1<=101 and b'\0' not in c and b'\x7f' not in c,'compact bounds')
        full=b'\x01\x7f\x1d'+bytes(c)+b'\0'
        need(len(full)<=ROW,'row bank bounds');return full.ljust(ROW,b'\0')
    def token(raw):
        if raw not in ids:ids[raw]=len(rows);rows.append(raw)
        i=ids[raw];need(i<32767,'bank count')
        return b'\x01\x7f\x1a'+bytes((32+(i//95**2)%95,32+(i//95)%95,32+i%95))+b'\0'
    def transform(pay):
        p=0;out=bytearray();check=bytearray();count=0
        while p<len(pay):
            if pay[p]==2:out.append(2);check.append(2);p+=1;continue
            need(pay[p]==1,'native row opcode');z=pay.index(0,p+1)+1;row=pay[p:z]
            compact=compact_row(row)
            if compact and len(row)>7:
                tok=token(compact);out.extend(tok);a,b,c=(v-32 for v in tok[3:6]);ix=a*95**2+b*95+c
                raw=rows[ix];need(raw[:3]==b'\x01\x7f\x1d','bank row');r=raw[3:raw.index(0,3)]
                j=0;check.append(1)
                while j<len(r):
                    if r[j]==0xf0:check.extend(r[j:j+2]);j+=2
                    else:need(32<=r[j]<=126 and table[r[j]],'compact ASCII');check.extend(bytes((0xf0,table[r[j]])));j+=1
                check.append(0);count+=1
            else:out.extend(row);check.extend(row)
            p=z
        need(bytes(check)==pay,'expanded byte identity')
        return bytes(out),count
    changes={};token_count=0
    # Allocate narrative rows first, preserving deterministic IDs. Dynamic records
    # retain any CP932/native marker row inline. Menus remain entirely direct.
    for kind in ('narrative','menu','dynamic'):
        for b,v in plans.items():
            if v['kind']!=kind or (kind=='dynamic' and not hybrid):continue
            if kind=='menu':changes[b]=v['target'];continue
            sp=[]
            for a,z,pay in v['spans']:
                t,c=transform(pay);token_count+=c;sp.append((a,z,t))
            changes[b]=replace_spans(b,sp)
    need(len(rows)==(10529 if hybrid else 10299) and token_count==(8538 if hybrid else 7258),'bank inventory')
    # Old legacy and indexed bank byte ranges remain intact. Change only the
    # legacy count immediate and file-offset immediate pair in the loaded hook.
    base=(len(elf)+2047)//2048*2048
    need(elf[COUNT_SITE:COUNT_SITE+4]==struct.pack('<I',0x2d090000|COUNT0),'count instruction pin')
    need(elf[BASE_SITE:BASE_SITE+8]==struct.pack('<II',0x3c08001c,0x35080000),'base instructions pin')
    out=bytearray(elf)
    struct.pack_into('<I',out,COUNT_SITE,0x2d090000|len(rows))
    struct.pack_into('<II',out,BASE_SITE,0x3c080000|(base>>16),0x35080000|(base&65535))
    restored=bytearray(out);restored[COUNT_SITE:COUNT_SITE+4]=elf[COUNT_SITE:COUNT_SITE+4];restored[BASE_SITE:BASE_SITE+8]=elf[BASE_SITE:BASE_SITE+8]
    need(restored==elf,'ELF code isolation')
    out.extend(bytes(base-len(out)));out.extend(b''.join(rows))
    need(out[BANK0:BANK0+ROW*COUNT0]==elf[BANK0:BANK0+ROW*COUNT0] and out[BANK1:len(elf)]==elf[BANK1:],'prior bank preservation')
    need(out[base:base+ROW*COUNT0]==elf[BANK0:BANK0+ROW*COUNT0],'legacy ID preservation')
    return changes,bytes(out),dict(old_rows=COUNT0,rows=len(rows),new_rows=len(rows)-COUNT0,token_occurrences=token_count,bank_base=base,bank_sha256=ac.sha(b''.join(rows)),elf_sha256=ac.sha(out))
def install(original,prior,payloads,out,hybrid):
    need(ac.fsha(original)==ORIGINAL and ac.fsha(prior)==PRIOR and not out.exists(),'ISO pins/new output')
    orig,rr,plans=load_payloads(original,payloads);cur,_,_=ac.unpack_talks(prior);cr={n:ac.records(t) for n,t in cur.items()}
    oldelf=prev.c.m.eboot(prior)[1];banked,elf,bankqa=bank_plans(original,oldelf,plans,hybrid)
    changes=collections.defaultdict(dict);keys=[]
    for b,target in banked.items():
        v=plans[b];keys.extend(v['keys'])
        for n,i,ev in v['copies']:
            need(cr[n][i][0]==ev and cr[n][i][2]==b and i not in changes[n],('prior physical conflict',n,i))
            changes[n][i]=target
    need(len(keys)==(294 if hybrid else 221),'installation count')
    pack=bytearray(ac.read(prior,508264448,3362798));source=ac.read(original,508264448,3362798)
    expected={};capacity={}
    for h in range(16,16+44*struct.unpack_from('<I',pack,12)[0],44):
        n=pack[h:h+32].split(b'\0')[0].decode()
        if n not in changes:continue
        o,z=struct.unpack_from('<II',source,h+32);oo,zz=struct.unpack_from('<II',pack,h+32)
        need(o==oo and zz==len(cur[n]) and z==len(orig[n]),'fixed PACK extent')
        t=prev.c.compact.fixed_member(cur[n],changes[n],[],z);expected[n]=t
        struct.pack_into('<I',pack,h+36,len(t));pack[o:o+z]=t.ljust(z,b'\0');capacity[n]=z-len(t)
    need(len(pack)==3362798,'PACK extent')
    start_size=struct.unpack('<I',ac.read(prior,52920,4))[0]
    start=ac.read(prior,511639552,start_size)
    with tempfile.TemporaryDirectory() as tmp:
        exe=P(tmp)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
        cs,t,pad=prev.rebuild_start(start,changes['talk00.dat'],len(orig['talk00.dat']),exe)
    expected['talk00.dat']=t;capacity['talk00.dat']=len(orig['talk00.dat'])-len(t)
    need(len(cs)<=5012594 and capacity['talk00.dat']>=0,'START extent')
    before=ac.directory(prior)
    try:
        reloc=ac.relocate(prior,out,elf)
        with out.open('r+b') as f:
            f.seek(508264448);f.write(pack)
            f.seek(511639552);f.write(cs.ljust(5012594,b'\0'))
            f.seek(52920);f.write(ac.encboth(len(cs)))
        actual,ph,sh=ac.unpack_talks(out)
        need(actual=={**cur,**expected} and prev.c.m.eboot(out)[1]==elf,'ISO readback')
        preserved=0;physical=0
        for n,rs in cr.items():
            nr=ac.records(actual[n]);need(len(nr)==len(rs),'record count')
            for i,((ev,o,b),(v,oo,bb)) in enumerate(zip(rs,nr)):
                need(ev==v and bb==(changes[n][i] if i in changes[n] else b+bytes(pad) if n=='talk00.dat' and i==len(rs)-1 else b),'record preservation')
                if i in changes[n]:physical+=1
                elif n!='talk00.dat' or i!=len(rs)-1:preserved+=1
        after=ac.directory(out);target_paths={'/PSP_GAME/SYSDIR/EBOOT.BIN','/PSP_GAME/USRDIR/SCRIPTPACK.DAT','/PSP_GAME/USRDIR/START_JP.LZS'}
        need(before.keys()==after.keys(),'directory inventory')
        other=0
        with prior.open('rb') as a,out.open('rb') as b:
            for k,(loc,z,pos,flag) in before.items():
                if k in target_paths or flag&2:continue
                need(after[k]==before[k],'other extent');a.seek(loc*2048);b.seek(loc*2048)
                for p in range(0,z,4<<20):
                    size=min(4<<20,z-p);need(a.read(size)==b.read(size),'other file')
                other+=1
        return dict(version='RC11O cumulative diagnostic',hybrid_dynamic=hybrid,base_before=1290,base_new=len(keys),base_total=1290+len(keys),base_pending=294-len(keys),physical_changes=physical,other_records=preserved,last_alignment_padding=pad,other_files_preserved=other,iso_sha256=ac.fsha(out),iso_bytes=out.stat().st_size,pack_sha256=ph,start_sha256=sh,compressed_start_bytes=len(cs),capacity=capacity,bank=bankqa,installed_keys=[list(k) for k in keys],dlc_modified=0,runtime_certified=False,release_allowed=False)
    except BaseException:
        out.unlink(missing_ok=True);raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('original','prior','payloads','output','report'):p.add_argument(k,type=P)
    p.add_argument('--hybrid-dynamic',action='store_true');p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();need(not a.report.exists(),'new report')
    q=install(a.original,a.prior,a.payloads,a.output,a.hybrid_dynamic)
    with a.report.open('x',encoding='utf-8') as f:json.dump(q,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in q.items() if k!='installed_keys'},indent=2))
