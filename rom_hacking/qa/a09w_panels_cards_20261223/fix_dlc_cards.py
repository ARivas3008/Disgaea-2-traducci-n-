"""Apply four specific script-command translations; preserve native lengths and DLC member extents."""
from scan_dlc import *
from native_b import lzs_replay
from make_recovery_v import build as make_delta
import subprocess,tempfile
P=Path(__file__).resolve().parent
def exact_encode(blob,target):
 new=lzs_replay(blob,target)
 if len(new)>len(blob):
  with tempfile.TemporaryDirectory() as td:
   a,b,c=[Path(td)/n for n in ['raw','replay','exact']];a.write_bytes(target);b.write_bytes(new)
   subprocess.run([str(P/'exact_lzs'),str(a),str(b),str(c),str(len(blob))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);new=c.read_bytes()
 elif len(new)<len(blob):
  need=len(blob)-len(new);mark=new[12];res=bytearray(new[:16]);i=16;pos=0
  while i<len(new):
   l=i;c=new[i];i+=1;n=1
   if c==mark:
    d=new[i];i+=1
    if d!=mark:n=new[i];i+=1
   if need and n>3:
    lit=bytes([x for k in target[pos:pos+n] for x in ([k,k] if k==mark else [k])]);gap=len(lit)-(i-l)
    if 0<gap<=need:res.extend(lit);need-=gap
    else:res.extend(new[l:i])
   else:res.extend(new[l:i])
   pos+=n
  assert not need;struct.pack_into('<I',res,8,len(res)-4);new=bytes(res)
 assert len(new)==len(blob) and dec(new)==target
 return new
# The first line preserves the original scene's dash; other lines balance
# padding left/right within the fixed-length script string command.
rows=[
 ('それから２時間後───',b'Dos horas despu\xf0As---'),
 ('仲間たちの必死の捜索のかいあって',b'Sus amigos, tras buscarlo sin'),
 ('自室のベッドで泣き濡れていた',b'descanso, hallaron a Adell'),
 ('アデルが無事に発見された……。',b'a salvo, llorando en su cama.'),
]
def fix_script(b):
 out=bytearray(b);log=[]
 for p,t in rows:
  raw=p.encode('cp932');src=b'\x32'+bytes([len(raw)+1])+raw+b'\0'
  assert b.count(src)==1,(p,b.count(src));i=b.index(src)
  assert len(t)<=len(raw)
  extra=len(raw)-len(t)
  payload=b' '*(extra//2)+t+b' '*(extra-extra//2)+b'\0'
  out[i+2:i+len(src)]=payload
  log.append({'offset':i,'command_size':len(src),'payload_bytes':len(t)})
 assert len(out)==len(b)
 return bytes(out),log
def fixed(b):
 m=dict(nis(b));blob=m['start_jp.lzs'];raw=dec(blob);members=dict(start(raw));a=members['script00.dat'];a2,log=fix_script(a)
 assert raw.count(a)==1;p=raw.index(a);new=raw[:p]+a2+raw[p+len(a):];assert len(new)==len(raw) and dict(start(new))=={**members,'script00.dat':a2}
 packed=exact_encode(blob,new);assert b.count(blob)==1;pos=b.index(blob);dst=b[:pos]+packed+b[pos+len(blob):]
 assert len(dst)==len(b);assert dict(nis(dst))=={**m,'start_jp.lzs':packed}
 return dst,log
def main(out):
 report={'base':'A09M, incorporates A09T and four narrative command translations','entries':[],'runtime_certified':False};cache={}
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for item in M['entries']:
   name=item['file'];base=A.read(name);h=sha256(base).hexdigest()
   if h not in cache:
    print('variant',name,flush=True);old=get(name);dst,log=fixed(old);delta=bytes(make_delta(base,dst));assert apply(base,delta)==dst
    fn=name.replace('.EDAT','.xdelta');z.writestr(fn,delta)
    cache[h]={'patch':fn,'patch_sha256':sha256(delta).hexdigest(),'source_sha256':h,'target_sha256':sha256(dst).hexdigest(),'bytes':len(dst),'fixed_commands':log,'all_member_extents_preserved':True}
    print('verified',name,len(delta),flush=True)
   report['entries'].append({'file':name,**cache[h]})
  z.writestr('MANIFIESTO.json',json.dumps(report,indent=2,ensure_ascii=False));z.writestr('LEEME.txt','Parches acumulativos para los 18 EDAT A09M exactos. Aplicar segun MANIFIESTO.json; no se aplican a DLC japoneses originales ni A09T. Incluyen A09T y la traduccion de cuatro comandos de las dos cartelas notificadas. Verificacion estructural, aun sin prueba visual.')
 with zipfile.ZipFile(out) as z:assert z.testzip() is None
 Path('QA_DLC_A09W.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print('PASS',len(cache),len(report['entries']),Path(out).stat().st_size,flush=True)
if __name__=='__main__':main(sys.argv[1])
