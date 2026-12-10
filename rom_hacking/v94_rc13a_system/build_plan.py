#!/usr/bin/env python3
"""Reconstruct the exact RC13A system bundle from local original and RC12Y files."""
import argparse,base64,collections,gzip,hashlib,importlib.util,json,pathlib,re,struct,subprocess,tempfile
Path=pathlib.Path
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
a=argparse.ArgumentParser()
for key in ('repo','original','rc12y','dlc_original','dlc_rc12y','out'):
    a.add_argument(key,type=Path)
a=a.parse_args()
sf=module('sysfmt',a.repo/'rom_hacking/v93_s01/apply_system.py')
ec=module('editor_codec',a.repo/'rom_hacking/v92_p01/compile_master.py')
planb=(a.repo/'rom_hacking/v93_s01/system_plan.json').read_bytes()
masterb=(a.repo/'script/master/GAME_SCRIPT_MASTER.json').read_bytes()
assert sf.sha(planb)==sf.PLAN_SHA and ec.gitsha(masterb)==ec.MASTER_SHA
plan=json.loads(planb);master=json.loads(masterb)
codec=ec.Codec(ec.read_pinned(a.repo/'tools/font/v91_p01/glyph_manifest.json',ec.FONT_SHA))
orig=a.original;yiso=a.rc12y
assert sf.file_sha(orig)==sf.ISO_SHA and sf.file_sha(yiso)=="3d68f8baffcbefd58eb027012d8d6d669b7be971a3158e51ecd81dfb253d3bff"
assert not a.out.exists()
vplan=plan['variable'][0];groups={g['resource']:g['entries'] for g in master['system']}
fmt=re.compile(r'%(?:[-+ #0]*\d*(?:\.\d+)?[hlLzjt]*[diuoxXfFeEgGaAcspn%])')
def readstart(f):
    with f.open('rb') as x:
        x.seek(52920);sz=struct.unpack('<I',x.read(4))[0];x.seek(511639552);return x.read(sz)
def read_member(iso,suffix):
    row=next(x for x in sf.iso_members(iso) if x[0].endswith('/'+suffix))
    with iso.open('rb') as f:f.seek(row[1]*2048);return row,f.read(row[2])
def extract_edat_start(b):
    _,o,n,_=sf.edat_entries(b)['start_jp.lzs'];return b[o:o+n]
origassets=sf.assets(sf.decode(readstart(orig)));ya=sf.assets(sf.decode(readstart(yiso)))
oldv=re.findall(b'[^\x00]+',origassets[vplan['name']][8:]);yv=re.findall(b'[^\x00]+',ya[vplan['name']][8:])
vmrow,vm=read_member(yiso,'START_VM_JP.LZS');va=sf.assets(sf.decode(vm))
VM_SPECS={'THIEF.dat': (28, [(8, 21)]), 'WISH.dat': (92, [(18, 31), (49, 51)]), 'darksun1.dat': (40, [(8, 24)]), 'darksun2.dat': (40, [(8, 25)]), 'judgment.dat': (64, [(8, 33)]), 'pirate.dat': (122, [(8, 22)]), 'room.dat': (64, [(8, 32)]), 'senator.dat': (64, [(9, 23)]), 'zukan.dat': (388, [(12, 21), (33, 45), (78, 45), (123, 45), (168, 45), (213, 45), (258, 45), (303, 45), (348, 48)])}
def db_patch(current):
    sf.variable(origassets[vplan['name']],vplan)
    vals=re.findall(b'[^\x00]+',current[8:]);assert len(vals)==1105
    out=[]
    for i,(jp0,b,row) in enumerate(zip(oldv,vals,vplan['rows'])):
        assert int(groups['base/InProgramTxtDB.dat'][i][0])==i and jp0.decode('cp932')==groups['base/InProgramTxtDB.dat'][i][3]
        if b!=jp0:
            assert b==yv[i];tgt=b
        elif yv[i]!=jp0:tgt=yv[i]
        elif i==258:tgt=b'abcdefghij'
        else:tgt=bytes.fromhex(row[2])
        assert fmt.findall(jp0.decode('cp932'))==fmt.findall(tgt.decode('cp932')) and b'\0' not in tgt
        out.append(tgt)
    sep=bytes.fromhex(vplan['separator_hex']);z=current[:8]+b''.join(x+sep for x in out)
    z+=b'\0'*(-len(z)%vplan['alignment'])
    assert re.findall(b'[^\x00]+',z[8:])==out
    return z
def fixed_patch(n,source,current,t,variant=None):
    base_source,base_current=origassets[n],ya[n]
    assert len(current)==len(source)==len(base_source)
    out=bytearray(current);changed=set()
    lookup={(int(e[0]),int(e[1])):e for e in groups['base/'+n]}
    specific=collections.defaultdict(list)
    if variant is not None:
        for key,rows in groups.items():
            if not key.startswith('base/') and key.endswith('/'+n):
                for e in rows:specific[(int(e[0]),int(e[1]),e[3])].append(e[4])
    for i,j,off,cap,he,state in t['rows']:
        b0=base_source[off:off+cap];s0=source[off:off+cap];c0=current[off:off+cap]
        jp,sep,pad=s0.partition(b'\0');assert sep and not any(pad)
        oldtr=base_current[off:off+cap];es=lookup[i,j][4]
        if c0!=s0:
            assert variant is None and c0==oldtr;tgt=c0.split(b'\0')[0]
        elif s0==b0 and oldtr!=b0:tgt=oldtr.split(b'\0')[0]
        elif s0==b0:tgt=bytes.fromhex(he) if he is not None else codec.encode(es)
        else:
            eslist=sorted(set(specific.get((i,j,jp.decode('cp932')),[])))
            if len(eslist)!=1:continue
            tgt=codec.encode(eslist[0])
        if len(tgt)>=cap or b'\0' in tgt or b'\n' in tgt:continue
        if fmt.findall(jp.decode('cp932'))!=fmt.findall(tgt.decode('cp932')):continue
        out[off:off+cap]=tgt.ljust(cap,b'\0');changed.update(range(off,off+cap))
    assert all(a0==b0 or i in changed for i,(a0,b0) in enumerate(zip(current,out)))
    return bytes(out)
def vm_patch():
    changes={}
    for n,(stride,fields) in VM_SPECS.items():
        b=va[n];out=bytearray(b);allowed=set();count=struct.unpack_from('<I',b)[0]
        assert struct.unpack_from('<II',b)==(count,count)
        for e in groups['base/'+n]:
            i,j,off=int(e[0]),int(e[1]),int(e[2],16);baseoff,cap=fields[j]
            assert off==baseoff+i*stride and off+cap<=8+(i+1)*stride
            jp,sep,pad=b[off:off+cap].partition(b'\0')
            assert sep and not any(pad) and jp.decode('cp932')==e[3]
            tgt=codec.encode(e[4])
            if len(tgt)>=cap or b'\0' in tgt or b'\n' in tgt or fmt.findall(e[3])!=fmt.findall(e[4]):continue
            out[off:off+cap]=tgt.ljust(cap,b'\0');allowed.update(range(off,off+cap))
        assert all(a0==b0 or i in allowed for i,(a0,b0) in enumerate(zip(b,out)))
        changes[n]=bytes(out)
    return changes
def patch_external(src,cur,inner_ref,inner_new,sstride,dstride,fields):
    nc,dc=struct.unpack_from('<II',src);ic,idc=struct.unpack_from('<II',inner_ref)
    assert nc==dc and ic==idc and len(src)==len(cur)
    assert 8+nc*sstride<=len(src) and 8+ic*dstride<=len(inner_ref)
    def identity(b,i,stride):return tuple(b[8+i*stride+o:8+i*stride+o+c].split(b'\0')[0] for o,c in fields)
    choices=collections.defaultdict(set)
    for i in range(ic):choices[identity(inner_ref,i,dstride)].add(identity(inner_new,i,dstride))
    out=bytearray(cur);allowed=set()
    for i in range(nc):
        key=identity(src,i,sstride);possible=choices[key]
        if len(possible)!=1:continue
        for (o,c),old,tr in zip(fields,key,next(iter(possible))):
            at=8+i*sstride+o
            if cur[at:at+c].split(b'\0')[0]!=old:
                assert cur[at:at+c].split(b'\0')[0]==tr;continue
            if tr==old:continue
            assert len(tr)<c
            out[at:at+c]=tr.ljust(c,b'\0');allowed.update(range(at,at+c))
    assert all(a0==b0 or i in allowed for i,(a0,b0) in enumerate(zip(cur,out)))
    return bytes(out)
def diff_ranges(old,new):
    assert len(old)==len(new);rr=[];i=0
    while i<len(old):
        if old[i]==new[i]:i+=1;continue
        j=i+1
        while j<len(old) and old[j]!=new[j]:j+=1
        rr.append([i,old[i:j].hex(),new[i:j].hex()]);i=j
    return rr
def resource_plan(old,new):
    if len(old)==len(new):return {'before':sf.sha(old),'after':sf.sha(new),'ranges':diff_ranges(old,new)}
    return {'before':sf.sha(old),'after':sf.sha(new),'replacement':base64.b64encode(gzip.compress(new,mtime=0)).decode()}
for t in plan['fixed']:sf.slot_rows(origassets[t['name']],t)
basechanges={vplan['name']:db_patch(ya[vplan['name']])}
for t in plan['fixed']:
    n=t['name'];basechanges[n]=fixed_patch(n,origassets[n],ya[n],t)
vmchanges=vm_patch()
_,outerchar=read_member(yiso,'CHAR.DAT');_,outercharjp=read_member(orig,'CHAR.DAT')
_,outerdun=read_member(yiso,'DUNGEON.DAT');_,outerdunjp=read_member(orig,'DUNGEON.DAT')
outercharnew=patch_external(outercharjp,outerchar,origassets['char.dat'],basechanges['char.dat'],258,246,[(0,23),(23,23)])
outerdunnew=patch_external(outerdunjp,outerdun,origassets['dungeon.dat'],basechanges['dungeon.dat'],80,80,[(0,21)])
with tempfile.TemporaryDirectory() as td:
    comp=Path(td)/'compress'
    subprocess.run(['g++','-O3','-std=c++17',str(a.repo/'rom_hacking/v93_s02/compress.cpp'),'-o',str(comp)],check=True)
    bs=readstart(yiso);bnew=sf.encode(bs,sf.rebuild(sf.decode(bs),basechanges),comp)
    vmnew=sf.encode(vm,sf.rebuild(sf.decode(vm),vmchanges),comp)
    assert sf.sha(bnew)=="4f3d35c3ba19a5cb6e1350bf910b428ce03f5ecc9803de69c025d8ac46f77bae" and sf.sha(vmnew)=="57b98e90d639ec83124d6e24495dc46778d821795f6dd1c5bb771f2ce024142d"
    baseplan={'source_iso':sf.file_sha(yiso),'target_iso':'7ee39f9226fb95b032fbf3aa9690a4974e0502eb1363d4788453f61469963d41','base_start':{'before':sf.sha(bs),'after':sf.sha(bnew),'size':len(bnew),'members':{n:resource_plan(ya[n],b) for n,b in basechanges.items() if ya[n]!=b}},'vm_start':{'before':sf.sha(vm),'after':sf.sha(vmnew),'size':len(vmnew),'members':{n:resource_plan(va[n],b) for n,b in vmchanges.items() if va[n]!=b}},'external':{'CHAR.DAT':resource_plan(outerchar,outercharnew),'DUNGEON.DAT':resource_plan(outerdun,outerdunnew)},'dlc':[]}
    pre={x['name']:x['before'] for x in json.loads((a.repo/'patcher/rc12t/menus/spacing_plan.json').read_text())['resources']}
    for lo,hi,hs,he,*_ in sf.VARIANTS:
        fn=f'DL_JP_{lo:02d}.EDAT'
        oe=(a.dlc_original/fn).read_bytes();ed=(a.dlc_rc12y/fn).read_bytes()
        assert sf.sha(oe)==he and sf.sha(extract_edat_start(oe))==hs
        oa=sf.assets(sf.decode(extract_edat_start(oe)));ca=sf.assets(sf.decode(extract_edat_start(ed)))
        changes={vplan['name']:db_patch(ca[vplan['name']])}
        for t in plan['fixed']:
            n=t['name'];changes[n]=fixed_patch(n,oa[n],ca[n],t,variant=lo)
        for n in ('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp'):
            assert sf.sha(ca[n])==pre.get(n,sf.sha(ya[n]));changes[n]=ya[n]
        ss=extract_edat_start(ed);zz=sf.encode(ss,sf.rebuild(sf.decode(ss),changes),comp)
        ee=sf.edat_replace(ed,zz);assert sf.edat_replace(ee,ss)==ed
        baseplan['dlc'].append({'first':lo,'last':hi,'input_edat':sf.sha(ed),'output_edat':sf.sha(ee),'start':{'before':sf.sha(ss),'after':sf.sha(zz),'size':len(zz),'members':{n:resource_plan(ca[n],b) for n,b in changes.items() if ca[n]!=b}}})
data=json.dumps(baseplan,ensure_ascii=False,separators=(',',':')).encode()
assert sf.sha(data)=='fdb98ab98a93b4975ab511e1448ab9875ba2807d5bc0088f1fe7a0f80ced10f3'
a.out.write_bytes(gzip.compress(data,mtime=0))
print("RC13A plan verified:",sf.sha(data))
