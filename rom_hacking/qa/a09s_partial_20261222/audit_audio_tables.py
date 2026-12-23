from pathlib import Path
import sys,mmap,hashlib,json,struct
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'a09q_work'))
from probe import Virtual,dec,start
sha=lambda b:hashlib.sha256(b).hexdigest()
def stats(p):
 with p.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as v:
  class D:
   def read(self,o,n):return v[o:o+n]
  t=Virtual.tree(D());out={}
  for n in ('SOUND_01_JP.DAT','SOUND_02_JP.DAT','START_JP.LZS'):
   a,z=t['/PSP_GAME/USRDIR/'+n];out[n]={'bytes':z,'sha256':sha(v[a:a+z])}
  a,z=t['/PSP_GAME/USRDIR/START_JP.LZS'];s=dict(start(dec(v[a:a+z])))
  return out,s['music.dat'],s['char.dat'],s['script00.dat']
a,am,ac,asc=stats(H.parent/'a09q_work'/'source.iso');b,bm,bc,bsc=stats(H/'runtime'/'A09S.iso')
assert all(a[n]==b[n] for n in ('SOUND_01_JP.DAT','SOUND_02_JP.DAT'))
assert len(am)==len(bm)==8960 and am[:8]==bm[:8]==struct.pack('<II',86,86)
diff=[]
for i in range(86):
 o=8+104*i;x=am[o:o+104];y=bm[o:o+104]
 assert x[:16]==y[:16] and x[96:]==y[96:]
 if x!=y:diff.append(i)
assert am[8+86*104:]==bm[8+86*104:]
assert asc==bsc
# char.dat field boundaries are supplied by the project's master, name/class lengths 23 bytes.
# Only Adell's original first record is verified; not a proof of the source of 3D.
assert ac[:8]==bc[:8] and len(ac)==len(bc)
x=ac[8:8+246];y=bc[8:8+246]
assert y[:23].split(b'\0')[0]==b'Adell' and y[23:46].split(b'\0')[0]==b'Cazador de demonios'
# exact byte difference for this record rather than assume all nontext offsets; verify reported.
report={'original':a,'a09s':b,'music_table':{'records':86,'record_bytes':104,'text_fields_ranges':[[16,40],[40,96]],'changed_records':len(diff),'all_nontext_fields_identical':True,'trailing_padding_equal':True},'script00_unchanged':True,'adell_record':{'name_and_class_correct':True,'record_nontext_range_46_246_equal':x[46:]==y[46:],'nontext_different_offsets':[i for i in range(46,246) if x[i]!=y[i]],'exact_hud_label_identified':False}}
(H/'QA_AUDIO_TABLES_AND_HUD.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
