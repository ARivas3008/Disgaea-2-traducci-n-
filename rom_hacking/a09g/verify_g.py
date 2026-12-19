"""Verify final ISO, A09F preservation, exact native graphics against emulator dumps."""
import sys, json, mmap, hashlib
from pathlib import Path
from edit_g import txp,NUM,N,iso_files,CLUT,unsw,decode
from fix_terms import fix,nis
sys.path[:0]=[str(Path(__file__).resolve().parent.parent/'a09f'),str(Path(__file__).resolve().parent.parent/'a09f_audit')]
from fit import width
from PIL import Image
import numpy as np
handles=[open(i,'rb') for i in sys.argv[1:4]]
a,b,c=[mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) for f in handles]
eo,en=iso_files(c)['/PSP_GAME/SYSDIR/EBOOT.BIN'];ey=c[eo:eo+en]
assert b[eo+NUM:eo+NUM+N]==c[eo+NUM:eo+NUM+N]
assert txp(b,'wbg11.txp')==txp(c,'wbg11.txp')
paths=list(Path(sys.argv[4]).rglob('089759e0acb235df2ed41ef0.png'));assert paths
paths2=list(Path(sys.argv[4]).rglob('09a23e50f5b69e10710fb239.png'));assert paths2
assert np.array_equal(CLUT[unsw(ey[NUM:NUM+N],256,256,4)],np.asarray(Image.open(paths[0]).convert('RGBA')))
rgba,_,_=decode(txp(c,'wbg11.txp')[1],False)
assert np.array_equal(rgba,np.asarray(Image.open(paths2[0]).convert('RGBA'))[:272,:480])
o,n=iso_files(a)['/PSP_GAME/USRDIR/SCRIPTPACK.DAT']
aa=dict(nis(a[o:o+n]));cc=dict(nis(c[o:o+n]));assert aa.keys()==cc.keys()
n1=n2=nt=0
for k,v in aa.items():
 if k.startswith('talk'):
  x,c1,c2,_=fix(v);assert x==cc[k];n1+=c1;n2+=c2;nt+=bool(c1 or c2)
 else:assert v==cc[k]
assert (nt,n1,n2)==(17,120,17)
r=json.loads(Path('report_g.json').read_text())
for row in r['edits']['widths']['entries']:
 i=row['id'];s=ey[0x18f000+i*112:0x18f000+(i+1)*112].split(b'\0')[0]
 assert width(ey,s)==row['after_width']<=426
assert hashlib.sha256(c).hexdigest()==r['output']['target_sha256']
audit=json.loads(Path('audit_all.json').read_text())
qa={'runtime_texture_pixel_difference':{'embedded_EBOOT':0,'wbg11':0},'graphics_final_identical_to_tested_build':True,'tutorial_tables_roundtrip':nt,'tutorial_option_replacements':n1,'tutorial_menu_reference_replacements':n2,'fourteen_widths_verified':True,'full_iso_audit':audit['summary'],'runtime_scope':'title and dumped native atlas on graphic-only intermediate; ISO final static verification, not full gameplay','output':r['output']}
Path('qa_g.json').write_text(json.dumps(qa,indent=2));print(json.dumps(qa,indent=2))
