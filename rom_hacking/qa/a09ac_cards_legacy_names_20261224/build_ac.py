"""A09AC fixed-extent script localization, from exact AB and A09M supplied sources."""
from pathlib import Path
from reflow import apply
from make_recovery_v import build
from native_b import dec,start,nis
from probe import Virtual
from fix_cards_ac import convert
import fix_vote
from fix_vote import exact_encode,sha,compose
import zipfile,json,mmap,sys,hashlib
P=Path(__file__).resolve().parent
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
AB='866860224c58ae37a26350c6679d86de7089967e2cceb5fda415a31fdff404b6'
ABPATCH='f270d5f56d561fde467d3c9959b5cca457b380dc3e487826640be1c9faa2fd51'
DLC_AB='f6db2c40674fba4ba40f008087218ad68b8ba9f8d5abf4ef764eea92b385ff8b'
def fix_start(blob,e):
 raw=dec(blob);m=dict(start(raw));before=m['script00.dat'];after,qa=convert(before,e)
 assert len(before)==len(after) and raw.count(before)==1
 at=raw.index(before);new=raw[:at]+after+raw[at+len(before):]
 assert len(new)==len(raw) and dict(start(new))=={**m,'script00.dat':after}
 fix=exact_encode(blob,new)
 assert len(fix)==len(blob) and dec(fix)==new
 qa.update({'script_before_sha256':sha(before),'script_after_sha256':sha(after),'other_START_members_identical':True})
 return fix,qa
def main(src,old,dlcbase,dlcold,folder):
 folder.mkdir(exist_ok=True,parents=True);out=folder/'Disgaea2_RC13D_P21_A09AC_FULL_ISO_Experimental.xdelta'
 with src.open('rb') as f,old.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  assert sha(s)==JP and sha(d)==ABPATCH;v=Virtual(d,s);t=v.tree();e=v.read(*t['/PSP_GAME/SYSDIR/EBOOT.BIN']);p='/PSP_GAME/USRDIR/START_JP.LZS';o,n=t[p];blob=v.read(o,n)
  fixed,qa=fix_start(blob,e);print('ISO cartelas',qa['commands_translated'],flush=True)
  fix_vote.AA=AB
  rep=compose(v,[(o,fixed)],out);rep['A09AB_iso_sha256']=rep.pop('A09AA_iso_sha256')
  rep.update({'cartelas':qa,'only_member_changed':'START_JP.LZS/script00.dat','EBOOT_and_audio_unchanged':True,'runtime_certified':False})
  (P/'QA_ISO_AC.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False)+'\n');print('ISO verified',rep['patch_sha256'],flush=True)
 assert sha(dlcold.read_bytes())==DLC_AB
 dlcout=folder/'Disgaea2_A09AC_DLC_ES_ACUMULATIVOS_DESDE_A09M.zip'
 A=zipfile.ZipFile(dlcbase);X=zipfile.ZipFile(dlcold);man=json.loads(X.read('MANIFIESTO.json'));cache={};report={'base':'A09M, incorporates A09AB, plus cartelas and progressive text localization','runtime_certified':False,'entries':[]}
 with zipfile.ZipFile(dlcout,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for ent in man['entries']:
   a=A.read(ent['file']);key=sha(a);assert key==ent['source_sha256']
   if key not in cache:
    delta=X.read(ent['patch']);assert sha(delta)==ent['patch_sha256'];oldbytes=apply(a,delta);assert sha(oldbytes)==ent['target_sha256']
    m=dict(nis(oldbytes));blob=m['start_jp.lzs'];fix,qa=fix_start(blob,e);assert oldbytes.count(blob)==1
    pos=oldbytes.index(blob);dst=oldbytes[:pos]+fix+oldbytes[pos+len(blob):];assert len(dst)==len(oldbytes) and dict(nis(dst))=={**m,'start_jp.lzs':fix}
    d=bytes(build(a,dst));assert apply(a,d)==dst
    name=ent['patch'];z.writestr(name,d);summary={k:v for k,v in qa.items() if k!='details'}
    cache[key]={**ent,'previous_target_sha256':sha(oldbytes),'target_sha256':sha(dst),'patch_sha256':sha(d),'cartelas':summary,'audio_and_other_members_unchanged':True}
    (P/(ent['file']+'.qa.json')).write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n');print('DLC verified',ent['file'],qa['commands_translated'],sha(dst),flush=True)
   report['entries'].append({**cache[key],'file':ent['file']})
  z.writestr('MANIFIESTO.json',json.dumps(report,indent=2,ensure_ascii=False));z.writestr('LEEME.txt','Aplicar sobre los 18 EDAT A09M exactos (no sobre A09AB ni originales), según MANIFIESTO.json. Incluye todo A09AB y las cartelas progresivas. Verificación estructural; no prueba visual completa.')
 with zipfile.ZipFile(dlcout) as z:assert z.testzip() is None
 assert len(cache)==5 and len(report['entries'])==18
 (P/'QA_DLC_AC.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
 print('DLC package',sha(dlcout.read_bytes()),flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
