from pathlib import Path
import sys,struct,collections,hashlib,json
from native_b import nis,start,dec,atlas,unsw,decode
from PIL import Image,ImageDraw
import numpy as np
sha=lambda b:hashlib.sha256(b).hexdigest()
def blocks(b):
 n=struct.unpack_from('<I',b)[0];p=16
 for i in range(n):
  z=struct.unpack_from('<I',b,p)[0];q=b[p:p+z];assert len(q)==z;yield struct.unpack_from('<H',q,4)[0],b'\1\0\0\0'+b'\0'*12+q;p+=z
 assert p==len(b)

def thumbs(b,tag):
 out=[]
 for idx,raw in blocks(b):
  z=struct.unpack_from('<9I',raw,40);nt=(z[5]-z[4])//12
  for j in range(nt):
   a=atlas(raw,0,j);w,h,nb=a['w'],a['h'],a['nb'];
   if not w or not h:continue
   try:
    q=unsw(a['raw'],w,h,nb) if w*nb//8>=16 and h%8==0 else (np.frombuffer(a['raw'],np.uint8).reshape(h,w) if nb==8 else np.column_stack((np.frombuffer(a['raw'],np.uint8)&15,np.frombuffer(a['raw'],np.uint8)>>4)).reshape(h,w));paloff=a['paloffs'][0];n=16 if nb==4 else 256;pal=np.frombuffer(raw[paloff:paloff+n*4],np.uint8).reshape(n,4).copy();pal[:,3]=255;pal[0,3]=0;im=Image.fromarray(pal[q],'RGBA');out.append((f'{tag} {idx}/{j}',im,sha(a['raw'])))
   except (ValueError,IndexError,AssertionError) as er:print('skip',tag,idx,j,str(er))
 return out

def sheet(ims,name):
 for page in range(0,len(ims),48):
  group=ims[page:page+48];out=Image.new('RGB',(6*176,((len(group)+5)//6)*150),(50,55,60));d=ImageDraw.Draw(out)
  for i,(tag,im,*_) in enumerate(group):
   x=i%6*176;y=i//6*150;d.text((x+4,y+3),tag,fill='white');im=im.copy();im.thumbnail((169,126),Image.Resampling.NEAREST);out.paste(im,(x+4,y+20),im)
  out.save(f'work/{name}_{page//48}.png')
if __name__=='__main__':
 base=Path('work/extracted/A09AL/START_JP');bs={k:sha((base/k).read_bytes()) for k in ['FontB0000.txp','FontB0001.txp','sys2.txp','waku.txp','anm0000.dat']};bb=dict(blocks((base/'anm0000.dat').read_bytes()));print('base blocks',len(bb),list(bb))
 uniq={};cut={}; manifests=[];images=[];blocks_unique={};
 for i in range(18):
  q=dict(nis(Path(f'work/dlc_ag/DL_JP_{i:02}.EDAT').read_bytes())); ch=sha(q['cutinPack.dat']);cut[ch]=q['cutinPack.dat'];h=sha(q['start_jp.lzs']);
  if h not in uniq:
   s=dict(start(dec(q['start_jp.lzs'])));uniq[h]=s;matches={k:sha(s[k])==v for k,v in bs.items()};db=dict(blocks(s['anm0000.dat']));diff=[k for k,v in db.items() if k not in bb or bb[k]!=v];print(i,'members',matches,'anm blocks',len(db),'differences',diff)
   for k,v in db.items():
    if sha(v) not in blocks_unique:blocks_unique[sha(v)]=(k,v)
   for k in bs:
    if not k.endswith('.txp'):continue
    a,*_=decode(s[k],sw=bool(struct.unpack_from('<H',s[k],12)[0]));images.append((f'{i} {k}',Image.fromarray(a,'RGBA')))
  manifests.append({'dlc':i,'start':h,'cutin':ch})
 print('unique starts',len(uniq),'cutin',len(cut),'unique resident animation blocks',len(blocks_unique));ims=[]
 for k,v in blocks_unique.values():ims+=thumbs(v,'START')
 print('resident atlases',len(ims));sheet(ims,'resident');ims=[]
 for c in cut.values():
  for k,v in nis(c):
   try:ims+=thumbs(dec(v),'CUT')
   except Exception as e:print('cut failed',k,e)
 print('cutin atlases',len(ims));sheet(ims,'cutin');sheet(images[:4],'txp');Path('work/graphics_inventory.json').write_text(json.dumps({'dlc':manifests,'unique_start_variants':len(uniq),'unique_cutinpack':len(cut),'resident_blocks':len(blocks_unique),'cutin_atlases':len(ims)},indent=2))
