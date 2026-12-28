from graphics_am import *
seen={}; imgs=[];cnt={}
for i in (0,5,9,13,17):
 d=dict(start(dec(dict(nis(Path(f'work/dlc_ag/DL_JP_{i:02}.EDAT').read_bytes()))['start_jp.lzs'])))['face.dat'];n=struct.unpack_from('<I',d)[0];p=(4+n*2+15)//16*16;ids=struct.unpack_from('<'+'H'*n,d,4);cnt[i]=n
 for ident in ids:
  z=struct.unpack_from('<I',d,p)[0];assert z>0;raw=d[p+16:p+16+z];a,q,pal=decode(raw,sw=bool(struct.unpack_from("<H",raw,12)[0]));p+=z+16
  if sha(raw) in seen:continue
  seen[sha(raw)]=ident;imgs.append((str(ident),Image.fromarray(a,'RGBA')))
 assert p==len(d)
print(cnt,len(imgs));sheet(imgs,'faces');
