#!/usr/bin/env python3
"""Merge the RC11O shared TALK00 overlay into RC11R, preserving all 120 DLC keys.
Local-only generation. Verify actual full inputs when available; resource hashes
are independently checked even when an explicitly padded fixture is used.
"""
import pathlib,sys,json,hashlib,collections,struct,subprocess,tempfile,shutil
P=pathlib.Path
root,original,base,dlc,rc11r,out,report=map(P,sys.argv[1:])
rh=root/'rom_hacking'
sys.path[:0]=[str(rh/'v94_rc10g'),str(rh/'v94_rc10f'),str(rh/'v94_rc11d')]
import audit_coexistence as ac
import merge_rc08 as elf
import mass_reinsert as m
st=m.prev.st;ds=m.prev.ds
FONT=('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp')
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
q=json.loads((rh/'v94_rc11o/QA_CUMULATIVE_RUNTIME.json').read_text())
r=json.loads((rh/'v94_rc11r_dlc/QA_NATIVE.json').read_text())
o,ph,sh=ac.unpack_talks(original);c,cph,csh=ac.unpack_talks(base)
need((ph,sh)==('9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812','16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18'),'original resource hashes')
need(cph==q['candidate']['pack_sha256'] and csh==q['candidate']['start_sha256'] and sha(elf.eboot(base)[1])==q['candidate']['elf_sha256'],'RC11O resource hashes')
bo=ac.records(o['talk00.dat']);bc=ac.records(c['talk00.dat'])
need(len(bo)==len(bc) and all(a[0]==b[0] for a,b in zip(bo,bc)),'base record topology')
changed={}
for (ev,_,b),(ev2,_,nb) in zip(bo,bc):
 if b==nb or b.rstrip(b'\0')==nb.rstrip(b'\0'):continue
 need((ev,b) not in changed or changed[ev,b]==nb,'base alias conflict');changed[ev,b]=nb
need(len(changed)==641,'base changes')
d=ac.directory(base)['/PSP_GAME/USRDIR/START_JP.LZS'];ba=st.assets(st.decode(ac.read(base,d[0]*2048,d[1])))
keys={int(x['key'][3]) for x in r['installed_keys']};need(len(keys)==120,'DLC keys')
out.mkdir();results=[]
try:
 with tempfile.TemporaryDirectory() as tmp:
  exe=P(tmp)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(rh/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
  for v in r['variants']:
   lo,hi=v['first'],v['last_exclusive'];name=f'DL_JP_{lo:02d}.EDAT'
   ed=(dlc/name).read_bytes();rd=(rc11r/name).read_bytes()
   need(sha(ed)==v['source_edat_sha256'] and sha(rd)==v['edat_sha256'],'DLC pins')
   src=st.get(rd);raw=st.decode(src);a=st.assets(raw);ix=st.index(raw)
   oa=st.assets(st.decode(st.get(ed)));orr=ac.records(oa['talk00.dat']);rr=ac.records(a['talk00.dat'])
   need(len(orr)==len(rr)==1965 and all(x[0]==y[0] for x,y in zip(orr,rr)),'record topology')
   need(all(a[n]==ba[n] for n in FONT),'base/DLC font consistency')
   ch={};covered=set()
   for i,(ev,_,b) in enumerate(orr):
    if (ev,b) in changed:
     need(i not in keys and rr[i][2]==b,'DLC overlay conflict')
     ch[i]=changed[ev,b];covered.add((ev,b))
   need(len(ch)==530,'shared base physical matches')
   # Different variants of an event cannot be blindly overwritten. Prove that
   # all remaining event IDs either do not occur or have DLC-specific text
   # already compiled, with no unlocalized native rows outside those keys.
   byev=collections.defaultdict(list)
   for i,(ev,_,b) in enumerate(orr):byev[ev].append((i,b))
   absent=0;alternate=0
   for ev,b in changed:
    if (ev,b) in covered:continue
    if ev not in byev:absent+=1;continue
    for i,b2 in byev[ev]:
     need(i in keys or not m.np.native_rows(b2),'unresolved shared text: '+str((ev,i)))
    alternate+=1
   need((absent,alternate)==(10,101),'shared alternate counts')
   t=a['talk00.dat'];cap=len(t)+sum(max(0,len(x)-len(rr[i][2])) for i,x in ch.items())
   new=m.prev.c.compact.fixed_member(t,ch,[],cap)
   pad=(-(ix['fontB.fnt'][0]+len(new)-len(t)))%16
   newraw=ds.rebuild(raw,{'talk00.dat':new+bytes(pad)});ar=st.assets(newraw);ni=st.index(newraw)
   need(ar=={**a,'talk00.dat':new+bytes(pad)} and all(ni[n][0]%16==0 for n in FONT),'asset readback and font alignment')
   nr=ac.records(ar['talk00.dat']);need(len(nr)==len(rr),'record count')
   for i,((ev,_,b),(ev2,_,b2)) in enumerate(zip(rr,nr)):
    need(ev==ev2 and b2==ch.get(i,b)+(bytes(pad) if i==len(rr)-1 else b''),'record preservation')
   need(all(nr[i][2]==rr[i][2] for i in keys),'preserve all 120 DLC blocks')
   cs=ds.encode(src,newraw,exe);need(st.decode(cs)==newraw,'compression readback')
   target=st.replace_start(rd,cs);need(st.replace_start(target,src)==rd,'EDAT inverse')
   for i in range(lo,hi):
    n=f'DL_JP_{i:02d}.EDAT';need((dlc/n).read_bytes()==ed and (rc11r/n).read_bytes()==rd,'variant source copy')
    (out/n).write_bytes(target);need((out/n).read_bytes()==target,'disk readback')
   results.append(dict(first=lo,last_exclusive=hi,source_edat_sha256=sha(ed),rc11r_sha256=sha(rd),target_edat_sha256=sha(target),start_sha256=sha(cs),talk_sha256=sha(ar['talk00.dat']),start_bytes=len(cs),talk_bytes=len(ar['talk00.dat']),shared_records=len(ch),dlc_records=120,padding=pad,alternate_events=alternate,absent_events=absent))
   print(json.dumps(results[-1]),flush=True)
 pb=(dlc/'PARAM.PBP').read_bytes();need(sha(pb)==r['param_pbp_sha256'],'PARAM pin');(out/'PARAM.PBP').write_bytes(pb)
 report.write_text(json.dumps(dict(version='RC11R+RC11O shared overlay',variants=results,base_shared_per_variant=530,dlc_per_variant=120,edats=18,runtime_certified=False,release_allowed=False),indent=2)+'\n')
except BaseException:
 shutil.rmtree(out,ignore_errors=True);raise
