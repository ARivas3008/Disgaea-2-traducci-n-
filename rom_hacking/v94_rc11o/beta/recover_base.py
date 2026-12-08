"""Recover historical base ISOs only. Every checkpoint is pinned to the published hash."""
import pathlib as pl,sys,inspect,collections,hashlib, json,subprocess,time,os
P=pl.Path;root=P.cwd();rh=root/'rom_hacking';local=root/'local';work=local/'build';original=local/'original.iso';dlc=local/'dlc';elf=local/'home/.config/ppsspp/PSP/SYSTEM/DUMP/ULJS00183_EBOOT.BIN'
sys.path[:0]=[str(rh/n) for n in ('v94_rc11a','v94_rc11b','v94_rc11c','v94_rc11d','v94_rc11e','v94_rc11f','v94_rc11g','v94_rc11o')]
import extend_reviewed as a, install_choices as b, install_fixed as c,mass_reinsert as d, install_more_choices as e, base_batch as f,base_scene_batch as g,install_bank as o
ac=c.ac
def need(cond,msg):
 if not cond:raise ValueError(msg)
def stage(n,h,fn):
 dest=work/(n+'.iso');print('Building',n,flush=True)
 if not dest.exists():
  q=fn(dest);(work/(n+'_base_only.json')).write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 need(ac.fsha(dest)==h,(n,ac.fsha(dest),h));print('VERIFIED',n,h,flush=True);return dest
prior=work/'RC10H_combined_diagnostic.iso'
while not prior.exists() or not '"combined_sha256"' in (local/'rebuild.log').read_text():
 if 'Traceback (most recent call last)' in (local/'rebuild.log').read_text():raise RuntimeError('RC10I build failed')
 time.sleep(2)
need(ac.fsha(prior)=='9e64f21dbe4cf6d40ecbb2ec1a5cea4d0468016a31afd6b971626f164cf8dd25','RC10I')
prior=stage('RC11A','e65622ff846255c20bfd0c712e55fdafaabc469e38bb671bc5181d5d126fcb95',lambda out:a.build(original,elf,work/'RC08_aligned.iso',work/'RC04_START.LZS',prior,dlc,out))
prior=stage('RC11B','babfdfa47f66e77af63504041d605970103a3f5917fe358add8fd9b4037af97b',lambda out:b.build(original,prior,out))
# Restrict exactly the two historical prepare functions to base-only changes.
# The earlier source bundle is separately verified by Git blob hashes.
def splice(src, start, end, replacement):
 need(src.count(start)==1 and src.count(end)==1,'source boundary');x=src.index(start);y=src.index(end,x);return src[:x]+replacement+src[y:]
sc=inspect.getsource(c.prepare)
sc=splice(sc,'    dos=[];dcs=[];eds=[]\n','    master=np.pinned',"    dos=[];dcs=[];eds=[]\n    for (lo,hi,eh,sh) in ra.VARIANTS:\n        oe=(dlc_original/f'DL_JP_{lo:02d}.EDAT').read_bytes()\n        need(ac.sha(oe)==eh and ac.sha(st.get(oe))==sh,'original DLC pin')\n        dos.append(ac.records(st.assets(st.decode(st.get(oe)))['talk00.dat']))\n")
sc=splice(sc,'    for dr,cr in zip(dos,dcs):\n','    need(sum(map(len,changes.values()))==358', '')
ns=dict(vars(c));exec(compile(sc,'base_only_rc11c','exec'),ns);prep_c=ns['prepare']
se=inspect.getsource(e.prepare);se=splice(se,'    for (lo,hi,eh,sh),pin,dr in zip(prev.ra.VARIANTS,PINS,dos):\n','    need(len(report)==12', '')
ns=dict(vars(e));exec(compile(se,'base_only_rc11e','exec'),ns);prep_e=ns['prepare']
def base_write(prior,out,prepare):
 old=f.prepare
 try:
  f.prepare=lambda *args:prepare();q=f.build(original,prior,out)
 finally:f.prepare=old
 return {k:v for k,v in q.items() if k not in ('base_before','base_new','base_total','base_pending','dlc_unchanged','total_static')}
def pc():
 orig,cur,changes,_,_,report,_=prep_c(original,prior,work/'extended_QA.json',dlc,None);return orig,cur,changes,report
prior=stage('RC11C','c6d09c183f0809aa42a76142cc013a99358a53eefa5000270fdeb92b305df1b4',lambda out:base_write(prior,out,pc))
def pd():
 orig,rr,dos,bybody,q=d.audit(original,dlc);cur,_,_=ac.unpack_talks(prior);changes=collections.defaultdict(dict)
 for n,rs in rr.items():
  cr=ac.records(cur[n])
  for i,(ev,off,body) in enumerate(rs):
   if body in bybody:
    need(cr[i][2]==body and cr[i][0]==ev,'prior base conflict');changes[n][i]=bybody[body]
 need(sum(map(len,changes.values()))==111,'base aliases');return orig,cur,changes,q['entries']
prior=stage('RC11D','3192e5784d6120908b38d0dabc04b4fae3580d019f28b50ffdaf16f7ab14efc4',lambda out:base_write(prior,out,pd))
def pe():
 orig,cur,changes,_,_,report,_=prep_e(original,prior,None,dlc,None);return orig,cur,changes,report
prior=stage('RC11E','021ca3ad7e4f1ea78ea52c4dbde8be0828c339729378312f17cb7f611306aca5',lambda out:base_write(prior,out,pe))
prior=stage('RC11F','c9a49ad3960b31da4da4aad7a7f7e84bd7a42587f2bbc3787f7a07ec2a9c5123',lambda out:f.build(original,prior,out))
prior=stage('RC11G','02e43177b5431f80996fc066eeb7df197164a2de60ab6e46abe5e825a7b12058',lambda out:g.build(original,prior,out))
prior=stage('RC11O','0ae0306931827e5a602e6a0f96af42b8ff90163bee20363491c504fa9df400e6',lambda out:o.install(original,prior,local/'payloads.json',out,True))
