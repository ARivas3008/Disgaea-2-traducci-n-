import sys,mmap,struct,json,csv,io,zipfile,glob,os
from pathlib import Path
import numpy as np
from PIL import Image
import native_support as g
from native_support import dec,start,decode
P=Path(__file__).parent
z=zipfile.ZipFile(os.environ['CATALOG'])
ROWS={x['identificador'].replace(' ',''):x for x in csv.DictReader(io.StringIO(z.read('INDICE.tsv').decode('utf-8-sig')),delimiter='\t') if x['edicion']=='JP'}
INV=json.loads((P/'inventory.json').read_text())['jp']
for name,row in ROWS.items():
 if name in ['Atlas88','Atlas213','Atlas235','Atlas239','Atlas248','Atlas297','Atlas385','Atlas469','Atlas470','Atlas475','Atlas518','Atlas142','bg515.txp','bg302.txp','bg314.txp','bg315.txp','Atlas846']:
  (P/f'{name}_JP.png').write_bytes(z.read(row['archivo_png']))
def entries(m,base,n):
 for i in range(struct.unpack_from('<I',m,base+12)[0]):
  p=base+16+44*i;k=m[p:p+32].split(b'\0')[0].decode();o,l=struct.unpack_from('<II',m,p+32);yield k,(base+o,l,p+36)
def plane(raw,w,h,nb,sw):
 if sw:return g.unsw(raw,w,h,nb)
 b=np.frombuffer(raw,np.uint8)
 if nb==8:return b.reshape(h,w).copy()
 a=np.empty(w*h,np.uint8);a[::2]=b&15;a[1::2]=b>>4;return a.reshape(h,w)
def encode(a,nb,sw):
 if sw:return g.sw(a,nb)
 return (a if nb==8 else a[:,::2]|(a[:,1::2]<<4)).tobytes()
def atlas(s,bi,ti):
 pos=16
 for i in range(bi):pos+=struct.unpack_from('<I',s,pos)[0]
 n=struct.unpack_from('<I',s,pos)[0];b=s[pos+4:pos+n];offs=struct.unpack_from('<9I',b,20)
 tex=list(struct.iter_unpack('<IHHBBBB',b[offs[4]-4:offs[5]-4]));pals=list(struct.iter_unpack('<II',b[offs[3]-4:offs[4]-4]))
 t,w,h,nb,*_=tex[ti];sz=w*h*nb//8;o=pos+t
 rect=list(struct.iter_unpack('<8H',b[offs[5]-4:offs[6]-4]))
 return dict(o=o,w=w,h=h,nb=nb,raw=s[o:o+sz],pos=pos,tex=tex[ti],pals=pals,paloffs=[pos+p[0] for p in pals],uv=[(i,r) for i,r in enumerate(rect) if r[0]==ti],hdr=struct.unpack_from('<10H',b))
def ref_for(a,s,name):
 ref=np.asarray(Image.open(P/f'{name}_JP.png').convert('RGBA'));cs=[]
 for sw in (False,True):
  try:q=plane(a['raw'],a['w'],a['h'],a['nb'],sw)
  except ValueError:continue
  for bank,k in enumerate(a['pals']):
   po=a['paloffs'][bank];p=np.frombuffer(s[po:po+4*(1<<a['nb'])],np.uint8).reshape(-1,4);im=p[q];sh=ref.shape
   if sh==im.shape:err=(np.any(ref!=im,axis=2)&((ref[:,:,3]>0)|(im[:,:,3]>0))).mean()
   else:err=1
   cs.append((err,sw,bank,q,p,im))
 return min(cs,key=lambda i:i[:3])
def get(m,name):
 row=ROWS[name];path=row['contenedor_referencia'];parts=path.split('/')
 if name.startswith('Atlas'):
  _,mem,bi,ti=parts
  if parts[0]=='START':
   o,l,_=INV['/PSP_GAME/USRDIR/START_JP.LZS'];s=dec(m[o:o+l]);s=dict(start(s))[mem];loc=None
  else:
   o,l,dir=MEM[mem];s=m[o:o+l];loc=(o,l,dir)
   if mem.endswith('.lzs'):s=dec(s)
  a=atlas(s,int(bi),int(ti));r=ref_for(a,s,name);return a,r,s,loc
 else:
  o,l,dir=TX[name];b=m[o:o+l];ref=np.asarray(Image.open(P/f'{name}_JP.png').convert('RGBA'));cs=[]
  for sw in (False,True):
   im,q,p=decode(b,sw);h,w=q.shape;rr=im[:ref.shape[0],:ref.shape[1]];err=(np.any(rr!=ref,axis=2)&((rr[:,:,3]>0)|(ref[:,:,3]>0))).mean() if rr.shape==ref.shape else 1;cs.append((err,sw,0,q,p,im))
  return dict(o=len(b)-q.size*(4 if len(p)==16 else 8)//8,w=w,h=h,nb=4 if len(p)==16 else 8,uv=None),min(cs,key=lambda i:i[:3]),b,(o,l,dir)
if __name__=='__main__':
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  MEM=dict(entries(m,*INV['/PSP_GAME/USRDIR/ANMPACK.DAT'][:2]));TX=dict(entries(m,*INV['/PSP_GAME/USRDIR/TXPPACK.DAT'][:2]))
  for name in ['Atlas142','bg515.txp']+sorted(f.name[:-7] for f in P.glob('*_JP.png')):
   if name in ('Atlas142','bg515.txp'):
    r=ROWS[name];(P/f'{name}_JP.png').write_bytes(z.read(r['archivo_png']))
   try:
    a,(err,sw,bank,q,p,im),s,loc=get(m,name)
    print(name,loc,'w,h,nb',a['w'],a['h'],a['nb'],'err',round(err,3),'sw',sw,'bank',bank,'uv',a['uv'],'pals',a.get('pals'))
    Image.fromarray(im).save(P/f'{name}_native.png')
   except Exception as e: print(name,type(e).__name__,str(e))
