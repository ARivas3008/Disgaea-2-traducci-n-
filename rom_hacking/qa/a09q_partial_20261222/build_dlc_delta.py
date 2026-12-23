"""DLC differential updates from supplied A09M archives, no EDAT output distributed."""
from build_delta import *

def fix_dialogue(raw):
 members=dict(start(raw));talk=members['talk00.dat'];rr=recs(talk);ev,body=rr[1716];assert ev==1465
 before=b'\x01'+encode("¡That's right! ¡Exactamente!")+b'\0';after=b'\x01'+encode('¡Exactamente!')+b'\0'
 assert sha(before)=='78a7986d196b74d9e7e931c821f3bdadb179eea06faf2ffc766091afc900ad8e' and body.count(before)==1
 # Exact inline row: shorter text; preserve the rest of this record and all others.
 newbody=body.replace(before,after);assert [x[0] for x in ROW.finditer(newbody)]==[after if x[0]==before else x[0] for x in ROW.finditer(body)]
 n=len(rr);head=bytearray(talk[:8+n*32]);out=bytearray()
 for i,(eid,b) in enumerate(rr):
  struct.pack_into('<I',head,8+i*32,len(out));out.extend(newbody if i==1716 else b)
 newtalk=bytes(head+out);assert recs(newtalk)==[(eid,newbody if i==1716 else b) for i,(eid,b) in enumerate(rr)]
 assert all(newtalk[12+i*32:40+i*32]==talk[12+i*32:40+i*32] for i in range(n))
 members['talk00.dat']=newtalk;return start_build(raw,members)

def compress(raw,old):
 marker=old[12];run=subprocess.run([str(P/'compress_opt'),str(marker)],input=raw,stdout=subprocess.PIPE,check=True);buf=bytearray(old[:16]);struct.pack_into('<II',buf,4,len(raw),len(run.stdout)+12);buf.extend(run.stdout);packed=bytes(buf);assert dec(packed)==raw;return packed

def dst_for(src):
 members=dict(nis(src));blob=members['start_jp.lzs'];raw=dec(blob);target=fix_dialogue(fix_start_term(raw));packed=compress(target,blob);n=struct.unpack_from('<I',src,12)[0];data=bytearray(src)
 for i in range(n):
  p=16+i*44;name=src[p:p+32].split(b'\0')[0].decode();o,z=struct.unpack_from('<II',src,p+32)
  if name=='start_jp.lzs':
   assert o+z==len(src) and src[o:o+z]==blob;struct.pack_into('<I',data,p+36,len(packed));data[o:]=packed;break
 else:raise AssertionError('missing START')
 target_bytes=bytes(data);assert dict(nis(target_bytes))=={**members,'start_jp.lzs':packed}
 return target_bytes

def binary_ops(src,dst):
 # Exact source matches; generic VCDIFF differential on user-supplied payloads.
 B=32;index={src[i:i+B]:i for i in range(0,len(src)-B+1,B)};pos=pending=0
 while pos+B<=len(dst):
  j=index.get(dst[pos:pos+B])
  if j is None:pos+=1;continue
  if pos>pending:yield(pending,pos-pending,None)
  n=B
  while pos+n+512<=len(dst) and j+n+512<=len(src) and src[j+n:j+n+512]==dst[pos+n:pos+n+512]:n+=512
  while pos+n<len(dst) and j+n<len(src) and src[j+n]==dst[pos+n]:n+=1
  yield(pos,n,j);pos+=n;pending=pos
 if pending<len(dst):yield(pending,len(dst)-pending,None)

def encode_delta(src,dst):
 # One window, source offset zero, safe COPY addresses only.
 dat=bytearray();inst=bytearray();adr=bytearray();p=0
 for at,n,s in binary_ops(src,dst):
  assert at==p and n>0;p+=n
  if s is None:dat.extend(dst[at:at+n]);inst.extend(b'\x01'+V(n))
  else:assert src[s:s+n]==dst[at:at+n];inst.extend(b'\x13'+V(n));adr.extend(V(s))
 assert p==len(dst);body=V(len(dst))+b'\0'+V(len(dat))+V(len(inst))+V(len(adr))+dat+inst+adr
 output=bytes.fromhex('d6c3c40000')+b'\x01'+V(len(src))+b'\0'+V(len(body))+body
 # Reconstruct target in memory solely to independently verify the differential.
 h=hashlib.sha256();pos=0
 for at,n,raw,s in spans(output):
  assert at==pos;v=output[raw:raw+n] if s is None else src[s:s+n];assert v==dst[at:at+n];h.update(v);pos+=n
 assert pos==len(dst) and h.hexdigest()==sha(dst)
 return output

def main():
 path=OUT/'Disgaea2_A09Q_DLC_ES_DIFERENCIALES_DESDE_A09M.zip';source=next((ROOT/'upload').glob('*zip'));assert sha(source.read_bytes())=='d11950a49e0f8ecb769793e465884fbab3c256207c33c6a25354db46236a05aa'
 rep={'source':'A09M DLC ZIP provided by user; applies to EDAT from A09M, not original Japanese EDAT','runtime_certified':False,'entries':[]};cache={}
 with zipfile.ZipFile(source) as z,zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
  expected=[f'DL_JP_{n:02d}.EDAT' for n in range(18)];assert sorted(z.namelist())==expected
  for name in expected:
   b=z.read(name);h=sha(b)
   if h not in cache:
    print('DLC variant compiling',name,flush=True);dst=dst_for(b);delta=encode_delta(b,dst);filename=name.replace('.EDAT','.xdelta');cache[h]={'patch':filename,'patch_sha256':sha(delta),'source_sha256':h,'target_sha256':sha(dst),'source_bytes':len(b),'target_bytes':len(dst),'patch_bytes':len(delta)};out.writestr(filename,delta);print('DLC verified',name, 'delta',len(delta),'target',len(dst),flush=True)
   rep['entries'].append({'file':name,**cache[h]})
  rep['variants']=len(cache);assert len(cache)==5;out.writestr('MANIFIESTO.json',json.dumps(rep,indent=2,ensure_ascii=False)+'\n');out.writestr('LEEME.txt','Aplicar los cinco deltas a los 18 EDAT A09M correspondientes según MANIFIESTO.json. Cada archivo de destino se verifica por SHA-256. No aplicar sobre los DLC japoneses originales. Correcciones parciales de terminología y un diálogo; no se ha probado en PPSSPP.\n')
 with zipfile.ZipFile(path) as z:assert z.testzip() is None
 (P/'QA_DLC.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False)+'\n');print('18 DLC PASS',path.stat().st_size,flush=True)
if __name__=='__main__':main()
