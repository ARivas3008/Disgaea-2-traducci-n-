#!/usr/bin/env python3
"""RC11O controlled resource relocation experiment, not a cumulative candidate.
Inputs remain local. Never publish original or modified ISO files.
"""
import argparse,hashlib,json,pathlib,shutil,struct,subprocess,sys,tempfile
P=pathlib.Path; HERE=P(__file__).resolve().parent; RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11n'))
import replay as n
ac=n.ac;prev=n.prev
def need(ok,msg):
    if not ok:raise ValueError(msg)
def resources(iso,exe):
    q,members,res=n.run(iso)
    need(q['prepared']==101 and q['physical_copies']==295,'RC11N coverage')
    pack0=ac.read(iso,508264448,3362798)
    count=struct.unpack_from('<I',pack0,12)[0]
    head=bytearray(pack0[:16+44*count]);pack=bytearray(head)
    for h in range(16,16+44*count,44):
        name=pack0[h:h+32].split(b'\0')[0].decode()
        off,z=struct.unpack_from('<II',pack0,h+32)
        b=members.get(name,pack0[off:off+z])
        pos=(len(pack)+2047)//2048*2048
        pack.extend(bytes(pos-len(pack)));pack.extend(b)
        struct.pack_into('<II',head,h+32,pos,len(b))
    pack[:len(head)]=head
    need(ac.sha(pack)=='db8c557270b59f693eeb66b63f925d8397d37f08ad7bc84e298f8d0f53ded52a','PACK pin')
    s0=ac.read(iso,511639552,5012594);raw=prev.st.decode(s0);assets=prev.st.assets(raw);ix=prev.st.index(raw)
    t=members['talk00.dat'];pad=(-(ix['fontB.fnt'][0]+len(t)-len(assets['talk00.dat'])))%16
    decoded=prev.ds.rebuild(raw,{**res,'talk00.dat':t+bytes(pad)})
    need(prev.st.assets(decoded)=={**assets,**res,'talk00.dat':t+bytes(pad)},'START asset roundtrip')
    ni=prev.st.index(decoded);need(all(ni[x][0]%16==0 for x in prev.FONT),'font alignment')
    cs=prev.ds.encode(s0,decoded,exe)
    need(prev.st.decode(cs)==decoded and ac.sha(cs)=='380079ce1c0abd26487ef8cdf050bbf4d3f80adfc6ce386f92656fd346dd4e2b','START pin')
    return bytes(pack),cs
def build(iso,dst,pack,cs,mode):
    need(not dst.exists() and dst.resolve()!=iso.resolve(),'new local destination')
    need(ac.fsha(iso)==ac.ISO,'source pin')
    before=ac.directory(iso)
    pn='/PSP_GAME/USRDIR/SCRIPTPACK.DAT';sn='/PSP_GAME/USRDIR/START_JP.LZS'
    pl,pz,ppos,_=before[pn];sl,sz,spos,_=before[sn]
    old_size=iso.stat().st_size;new_lba=old_size//2048
    new_size=(old_size+len(pack)+2047)//2048*2048
    do_pack=mode in ('both','pack');do_start=mode in ('both','start')
    need(len(cs)<=sz and old_size%2048==0,'resource bounds')
    try:
        shutil.copyfile(iso,dst)
        with dst.open('r+b') as f:
            if do_pack:
                f.seek(old_size);f.write(pack);f.write(bytes(new_size-old_size-len(pack)))
                f.seek(ppos+2);f.write(ac.encboth(new_lba));f.write(ac.encboth(len(pack)))
                f.seek(16*2048+80);f.write(ac.encboth(new_size//2048))
            if do_start:
                f.seek(sl*2048);f.write(cs);f.write(bytes(sz-len(cs)))
                f.seek(spos+10);f.write(ac.encboth(len(cs)))
        after=ac.directory(dst)
        targets=({pn} if do_pack else set())|({sn} if do_start else set())
        need(before.keys()==after.keys() and all(before[k]==after[k] for k in before if k not in targets),'directory preservation')
        tt,ph,sh=ac.unpack_talks(dst)
        need(ph==(ac.sha(pack) if do_pack else ac.sha(ac.read(iso,pl*2048,pz))) and sh==(ac.sha(cs) if do_start else ac.sha(ac.read(iso,sl*2048,sz))),'resource readback')
        count=0
        with iso.open('rb') as f,dst.open('rb') as g:
            for k,(loc,z,pos,flag) in before.items():
                if flag&2 or k in targets:continue
                f.seek(loc*2048);g.seek(loc*2048)
                for off in range(0,z,4<<20):
                    step=min(4<<20,z-off);need(f.read(step)==g.read(step),'other file changed: '+k)
                count+=1
        return dict(mode=mode,iso_sha256=ac.fsha(dst),iso_bytes=dst.stat().st_size,pack_sha256=ph,start_sha256=sh,records=sum(len(ac.records(x)) for x in tt.values()),unchanged_file_entries=count,pack_directory=after[pn],start_directory=after[sn],cumulative=False,runtime_certified=False,release_allowed=False)
    except BaseException:
        dst.unlink(missing_ok=True);raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=P);p.add_argument('output',type=P);p.add_argument('report',type=P);p.add_argument('--mode',choices=('both','pack','start'),default='both');p.add_argument('--diagnostic',action='store_true',required=True);a=p.parse_args()
    need(not a.report.exists(),'new report')
    with tempfile.TemporaryDirectory() as tmp:
        exe=P(tmp)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
        pack,cs=resources(a.original,exe)
    q=build(a.original,a.output,pack,cs,a.mode)
    with a.report.open('x',encoding='utf-8') as f:json.dump(q,f,indent=2);f.write('\n')
    print(json.dumps(q,indent=2))
