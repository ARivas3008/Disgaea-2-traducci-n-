import pathlib,sys,csv,zipfile,io,struct,mmap,glob,json
P=pathlib.Path(__file__).resolve().parent
def atlas_info(m):
 base=579371008;n=struct.unpack_from('<I',m,base+12)[0];members={}
 for i in range(n):
  p=base+16+44*i;k=m[p:p+32].split(b'\0')[0].decode();o,l=struct.unpack_from('<II',m,p+32);members[k]=(base+o,l)
 z=zipfile.ZipFile(glob.glob('recovered/*/Disgaea2_P14_Recursos_Visuales_JP_EN.zip')[0]);r=[x for x in csv.DictReader(io.StringIO(z.read('INDICE.tsv').decode('utf-8-sig')),delimiter='\t') if x['edicion']=='JP' and x['identificador'].startswith('Atlas') and int(x['pagina_pdf'])<61]
 for a in r:
  _,name,bi,ti=a['contenedor_referencia'].split('/');bi=int(bi);ti=int(ti)
  if name not in members:continue
  o,l=members[name];pos=o+16
  for i in range(bi):pos+=struct.unpack_from('<I',m,pos)[0]
  if not (o<=pos<o+l) or pos+4>=o+l or struct.unpack_from("<I",m,pos)[0]<64:continue
  n=struct.unpack_from('<I',m,pos)[0];b=m[pos+4:pos+n];h=struct.unpack_from('<10H',b);offs=struct.unpack_from('<9I',b,20)
  tex=list(struct.iter_unpack('<IHHBBBB',b[offs[4]-4:offs[5]-4]));pals=list(struct.iter_unpack('<II',b[offs[3]-4:offs[4]-4]))
  t,w,h,nb,*_=tex[ti];size=w*h*nb//8;off=pos+t
  # rectify selectors, palette bank zero is catalog reference; print all relevant UVs
  rect=list(struct.iter_unpack('<8H',b[offs[5]-4:offs[6]-4]))
  uv=[(i,r) for i,r in enumerate(rect) if r[0]==ti] # first member texture ID
  yield dict(a,id=int(a['identificador'].split()[1]),member=name,block=bi,texture=ti,block_offset=pos,plane_offset=off,w=w,h=h,nb=nb,pal_offsets=[pos+p[0] for p in pals],tex=tex,rect=uv,header=struct.unpack_from('<10H',b))
if __name__=='__main__':
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  l=list(atlas_info(m))
  (P/'anm_info.json').write_text(json.dumps(l,indent=2,ensure_ascii=False))
  for a in l:print(a['id'], a['member'],a['block'],a['texture'],(a['w'],a['h'],a['nb']),a['plane_offset'],a['pal_offsets'],'UV',a['rect'])
