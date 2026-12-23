"""A09X DLC: preserve locked characters and convert only fullwidth ??? fields.
Rebuild cumulative A09M deltas from private A09W DLC fixes.
"""
from encode_exact import *
from collections import Counter
A=zipfile.ZipFile(glob.glob('../inputs/*/*A09M_DLC*.zip')[0]);W=zipfile.ZipFile(glob.glob('../inputs/*A09W_DLC*.zip')[0]);M=json.loads(W.read('MANIFIESTO.json'))
def apply(a,d):return b''.join(d[db:db+n] if sb is None else a[sb:sb+n] for _,n,db,sb in spans(d))
def fixed(old):
 m=dict(nis(old));blob=m['start_jp.lzs'];raw=dec(blob);members=dict(start(raw));a=members['char.dat'];n=struct.unpack_from('<I',a)[0];stride=(len(a)-8)//n;assert stride==246 and n==500
 out=bytearray(a);changed=[]
 for i in range(n):
  p=8+i*stride
  for off in (0,23):
   pos=p+off;field=a[pos:pos+23]
   if field==b'\x81H'*3+b'\0'*17:
    out[pos:pos+23]=b'???'+b'\0'*20;changed.append([i,off])
 if not changed:return old,[]
 assert raw.count(a)==1;p=raw.index(a);new=raw[:p]+bytes(out)+raw[p+len(a):];assert len(new)==len(raw) and dict(start(new))=={**members,'char.dat':bytes(out)}
 packed=exact_encode(blob,new);assert old.count(blob)==1;k=old.index(blob);dst=old[:k]+packed+old[k+len(blob):]
 assert len(dst)==len(old) and dict(nis(dst))=={**m,'start_jp.lzs':packed}
 return dst,changed
def main(out):
 report={'base':'A09M; incorporates all A09W changes, replaces fullwidth placeholder only; runtime field safeguards in A09X ISO','entries':[],'runtime_certified':False};cache={}
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for item in M['entries']:
   name=item['file'];base=A.read(name);h=sha256(base).hexdigest();assert h==item['source_sha256']
   if h not in cache:
    print('variant',name,flush=True);d=W.read(item['patch']);old=apply(base,d);assert sha256(old).hexdigest()==item['target_sha256'];dst,log=fixed(old)
    delta=bytes(make_delta(base,dst)) if log else d;assert apply(base,delta)==dst
    fn=name.replace('.EDAT','.xdelta');z.writestr(fn,delta)
    cache[h]={'patch':fn,'patch_sha256':sha256(delta).hexdigest(),'source_sha256':h,'target_sha256':sha256(dst).hexdigest(),'bytes':len(dst),'A09W_narrative_commands':item['fixed_commands'],'fixed_locked_name_title_fields':log,'all_member_extents_preserved':True}
    print('verified',name,'fields',len(log),'delta',len(delta),flush=True)
   report['entries'].append({'file':name,**cache[h]})
  z.writestr('MANIFIESTO.json',json.dumps(report,indent=2,ensure_ascii=False));z.writestr('LEEME.txt','18 parches acumulativos sobre EDAT A09M exactos, no A09W ni originales. Conservan A09W y sustituyen los signos de interrogacion japoneses de personajes bloqueados por ???. No revelan personajes ni cambian estadisticas; requieren ISO A09X para las nuevas guardas de nombre/titulo. Ver MANIFIESTO.json. Validacion estructural, no visual.')
 with zipfile.ZipFile(out) as z:assert z.testzip() is None
 Path('QA_DLC_A09X.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print('PASS',len(cache),len(report['entries']),Path(out).stat().st_size,flush=True)
if __name__=='__main__':main(sys.argv[1])
