"""A09R: preserve native START extents while applying the user project's A09Q text edits."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'a09q_work'))
import build_dlc_delta as q
from build_delta import *

def member_offsets(raw):
 n=struct.unpack_from('<I',raw)[0];p=16+32*n;r={}
 for k,b in start(raw):r[k]=(p,len(b));p+=len(b)
 return r

def fixed_target(src):
 members=dict(nis(src));blob=members['start_jp.lzs'];raw=dec(blob);term=fix_start_term(raw);short=q.fix_dialogue(term)
 old=dict(start(term));new=dict(start(short));before=old['talk00.dat'];after=new['talk00.dat'];pad=len(before)-len(after)
 # A09K already established exact allocation padding after final record's NUL.
 assert pad>0 and len(before)%16==0 and before.endswith(b'\0') and after.endswith(b'\0')
 new['talk00.dat']=after+bytes(pad);target=start_build(term,new)
 assert len(target)==len(raw) and member_offsets(raw)==member_offsets(target)
 rr=recs(before);ar=recs(new['talk00.dat']);sr=recs(after)
 assert len(rr)==len(ar) and sr[:-1]==ar[:-1] and sr[-1][0]==ar[-1][0] and sr[-1][1]+bytes(pad)==ar[-1][1]
 assert all(rr[i]==ar[i] for i in range(len(rr)-1) if i!=1716)
 assert dict(start(target))=={**dict(start(raw)),'talk00.dat':new['talk00.dat'],'mitem.dat':new['mitem.dat']}
 packed=exact_encode(blob,target);assert len(packed)==len(blob) and dec(packed)==target
 n=struct.unpack_from('<I',src,12)[0];dest=bytearray(src)
 for i in range(n):
  pos=16+i*44;k=src[pos:pos+32].split(b'\0')[0].decode();o,z=struct.unpack_from('<II',src,pos+32)
  if k=='start_jp.lzs':
   assert src[o:o+z]==blob;dest[o:o+z]=packed;break
 else:raise ValueError('START not found')
 dst=bytes(dest);assert len(dst)==len(src) and dict(nis(dst))=={**members,'start_jp.lzs':packed}
 assert dst[:o]==src[:o] and dst[o+z:]==src[o+z:]
 return dst,{'padding':pad,'start_decoded_bytes':len(raw),'start_packed_bytes':len(blob),'all_member_extents_preserved':True}

def main():
 src=next((ROOT/'upload').glob('*zip'));assert sha(src.read_bytes())=='d11950a49e0f8ecb769793e465884fbab3c256207c33c6a25354db46236a05aa';dest=ROOT/'deliverables'/'Disgaea2_A09R_DLC_ES_ALINEACION_DESDE_A09M.zip';report={'base':'A09M (not Japanese originals); replaces A09Q DLC update','scope':'A09Q text changes plus restore exact native alignment and compressed extents','entries':[],'runtime_certified':False};cache={}
 with zipfile.ZipFile(src) as z,zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
  assert sorted(z.namelist())==[f'DL_JP_{i:02d}.EDAT' for i in range(18)]
  for name in sorted(z.namelist()):
   b=z.read(name);h=sha(b)
   if h not in cache:
    print('Repair',name,flush=True);dst,qa=fixed_target(b);patch=q.encode_delta(b,dst);filename=name.replace('.EDAT','.xdelta');cache[h]={**qa,'source_sha256':h,'target_sha256':sha(dst),'patch':filename,'patch_sha256':sha(patch),'source_bytes':len(b),'target_bytes':len(dst),'patch_bytes':len(patch)};out.writestr(filename,patch);print('PASS',name,len(patch),flush=True)
   report['entries'].append({'file':name,**cache[h]})
  report['variants']=len(cache);assert len(cache)==5
  out.writestr('MANIFIESTO.json',json.dumps(report,indent=2,ensure_ascii=False)+'\n');out.writestr('LEEME.txt','Parches diferenciales desde los 18 EDAT A09M; reemplazan los del ZIP A09Q. Aplicar el delta correspondiente por SHA-256. Conservan exactamente tamaño y alineación nativos. No incluyen EDAT ni certificación PPSSPP.\n')
 with zipfile.ZipFile(dest) as f:assert f.testzip() is None
 (HERE/'QA_DLC_ALIGNMENT.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print('DONE',dest.stat().st_size,sha(dest.read_bytes()),flush=True)
if __name__=='__main__':main()
