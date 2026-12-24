"""A09AF: cumulative, byte-preserving structure fixes against authenticated A09AE.
No audio edits, no generated image assets; modify native transforms/indices only.
"""
from pathlib import Path
import struct,hashlib,json,mmap,sys
import numpy as np
from native_b import dec,start,nis,atlas,unsw,sw
from probe import Virtual
from fit import width
from pag_probe import recs,ROW,decode
import fix_vote as base
base.AA='6375e41e64eac993a1e4281f4ccc26a2212626a69c774261dc48ae13af31ecce'
AE_PATCH='f5abcbff81af43444b14a6d69d6d79e0459529209f4bd2dd1203060392aa2965'
def word(b,p,old,new):
 assert struct.unpack_from('<I',b,p)[0]==old,hex(p)
 struct.pack_into('<I',b,p,new)
def jal(a):return 0x0c000000|((a>>2)&0x3ffffff)
def jump(a):return 0x08000000|((a>>2)&0x3ffffff)
def I(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def R(rs,rt,rd,fn):return rs<<21|rt<<16|rd<<11|fn
def replace_member(container,member,new,kind):
 d=dict(kind(container));old=d[member];assert len(old)==len(new)
 if kind==nis:
  n=struct.unpack_from('<I',container,12)[0]
  offs=[struct.unpack_from('<II',container,16+i*44+32)[0] for i in range(n) if container[16+i*44:16+i*44+32].split(b'\0')[0].decode()==member];assert len(offs)==1;p=offs[0]
 else:
  n=struct.unpack_from('<I',container)[0];p=16+32*n
  for name,x in kind(container):
   if name==member:break
   p+=len(x)
 assert container[p:p+len(old)]==old
 container[p:p+len(old)]=new
 assert dict(kind(container))[member]==new

def reflow_talk(b,e):
 # Four contiguous rows with exactly one page delimiter; no other opcodes
 # are shifted, no records change length, no bank references are replaced.
 n=struct.unpack_from('<I',b)[0];h=8+n*32
 out=bytearray(b);log=[]
 def valid(m):
  x=m[0][1:-1]
  if x.startswith(b'\x7f\x1a') and len(x)==5 and all(32<=z<=126 for z in x[2:]):
   ix=sum((z-32)*95**(2-j) for j,z in enumerate(x[2:]));p=0x392800+ix*128
   if p+128>len(e) or e[p:p+3]!=b'\x01\x7f\x1d':return False
   t=e[p+3:p+128].split(b'\0')[0]
   return bool(t) and width(e,t)<=350
  return bool(decode(x))
 for i,(ev,rb) in enumerate(recs(b)):
  p=h+struct.unpack_from('<I',b,8+32*i)[0]
  rr=list(ROW.finditer(rb));j=0
  while j<len(rr):
   k=j+1
   while k<len(rr) and rb[rr[k-1].end():rr[k].start()] in (b'',b'\x02'):k+=1
   seq=[rb[rr[z].end():rr[z+1].start()] for z in range(j,k-1)]
   if seq==[b'',b'',b'\x02'] and all(valid(m) for m in rr[j:k]):
    a,c=rr[j].start(),rr[k-1].end()
    new=rr[j][0]+rr[j+1][0]+b'\x02'+rr[j+2][0]+rr[j+3][0]
    assert len(new)==c-a and list(x[0] for x in ROW.finditer(new))==[x[0] for x in rr[j:k]]
    out[p+a:p+c]=new;log.append((i,ev,a))
   j=k
 assert len(out)==len(b)
 return bytes(out),log

def main(src,prev,dst):
 with src.open('rb') as f,prev.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  assert base.sha(s)==base.JP and base.sha(d)==AE_PATCH
  v=Virtual(d,s);tree=v.tree();p=lambda name: '/PSP_GAME/'+('SYSDIR/' if name=='EBOOT.BIN' else 'USRDIR/')+name
  def read(name):return v.read(*tree[p(name)])
  edits=[];report={}
  def add(name,new):
   old=read(name);assert len(old)==len(new)
   # only modified spans; unchanged extents continue to reference source.
   import re
   diff=np.frombuffer(old,np.uint8)!=np.frombuffer(new,np.uint8)
   ids=np.flatnonzero(diff)
   if len(ids):
    cuts=np.where(np.diff(ids)>16)[0]+1
    for run in np.split(ids,cuts):
     a,z=int(run[0]),int(run[-1])+1;edits.append((tree[p(name)][0]+a,bytes(new[a:z])))
   report.setdefault('modified_iso_members',[]).append(name)
  e=bytearray(read('EBOOT.BIN'))
  word(e,0xc5958,0x2407006a,0x240700ac)
  # Width helper is reached by two Item World summaries and a separate UI.
  # Restrict increased digit cell width to the two summary address ranges.
  va=0x08d40500;off=0x18a280
  code=[];labels={};branches=[]
  def emit(x):code.append(x)
  def lab(n):labels[n]=len(code)
  def br(op,rs,rt,n):branches.append((len(code),n));emit(I(op,rs,rt,0))
  emit(I(9,29,29,-16));emit(I(43,29,31,12));emit(I(43,29,4,8))
  emit(jal(0x08921530));emit(0)
  emit(I(35,29,8,44));emit(I(15,0,9,0x0885));emit(R(0,8,8,2)|(16<<6)) # srl t0,t0,16
  # high word compare (t1 must contain the high word, not its full address)
  code[-2]=I(9,0,9,0x0885)
  br(4,8,9,'scan');emit(I(9,0,9,0x088b))
  br(5,8,9,'done');emit(0)
  lab('scan');emit(I(35,29,8,8));emit(I(36,8,9,0));emit(I(9,9,10,-48));emit(I(11,10,11,10));br(4,11,0,'done');emit(0)
  lab('loop');emit(I(36,8,9,0));br(4,9,0,'done');emit(I(9,8,8,1))
  emit(I(9,9,10,-48));emit(I(11,10,11,10));br(4,11,0,'done');emit(0)
  emit(I(9,0,10,49));br(5,9,10,'other');emit(I(9,2,2,7));emit(I(9,2,2,3))
  lab('other');br(4,0,0,'loop');emit(0)
  lab('done');emit(I(35,29,31,12));emit(R(31,0,0,8));emit(I(9,29,29,16))
  # correct SRL instruction's rs field, rt and rd
  code[7]=(8<<16)|(8<<11)|(16<<6)|2
  for i,n in branches:code[i]|=(labels[n]-i-1)&65535
  helper=struct.pack('<'+'I'*len(code),*code)
  assert not any(e[off:off+len(helper)]) and len(helper)<0x200
  e[off:off+len(helper)]=helper
  word(e,0x1beb78,jal(0x08921530),jal(va))
  # Native popup measurement: match the existing kerned renderer, including bank markers.
  word(e,0xedae4,jump(0x089123a0),jump(0x08921530))
  # Recenter right-aligned popups inside the screen instead of letting the box overflow.
  for pos,old,new in [(0xeceb8,0xa6020090,I(9,0,8,468)),(0xecebc,0,R(8,20,8,35)),(0xecec0,0,R(8,2,9,42)),(0xecec4,0,R(8,9,2,11)),(0xecec8,0,0xa6020090)]:word(e,pos,old,new)
  # Two item level-up tooltips also used the legacy fixed-width estimator.
  for pos in (0x4c974,0xbb110):word(e,pos,jal(0x089123a0),jal(0x08921530))
  # Judicial portal: measured text 176 + 16 native margin = 192.
  for pos,old,new in [(0xbb84c,0x240400f5,0x2404010d),(0xbb858,0x240700d8,0x240700c0),(0xbb880,0x240400fd,0x24040115)]:word(e,pos,old,new)
  add('EBOOT.BIN',e)
  report['deployment']={'old_width':106,'new_width':172,'text_max_width':154,'right_panel_x':325}
  report['item_world']={'numeric_cell_width':15,'right_anchor':282,'popup_measures_kerned_text':True,'right_margin':12,'judicial_popup_width':192}
  raw=bytearray(dec(read('START_JP.LZS')))
  tbl=dict(start(raw));db=tbl['InProgramTxtDB.dat'];assert struct.unpack_from('<II',db)==(1105,1105)
  records=db[8:].split(b'\0\0');assert records[91]==b'Porcentaje de habitantes derrotados'
  records[91]=b'Habitantes derrotados (%)'
  newdb=db[:8]+b'\0\0'.join(records);newdb+=b'\0'*(len(db)-len(newdb))
  assert newdb[8:].split(b'\0\0')[:1105]==records[:1105]
  replace_member(raw,'InProgramTxtDB.dat',newdb,start)
  report['item_world']['percentage_label_width']=width(e,records[91])
  logs={}
  for name,b in tbl.items():
   if name.startswith('talk') and name.endswith('.dat'):
    new,log=reflow_talk(b,e)
    if log:replace_member(raw,name,new,start);logs[name]=log
  print('Encoding START',flush=True)
  add('START_JP.LZS',base.exact_encode(read('START_JP.LZS'),bytes(raw)))
  sc=bytearray(read('SCRIPTPACK.DAT'))
  for name,b in list(nis(sc)):
   if name.startswith('talk') and name.endswith('.dat'):
    new,log=reflow_talk(b,e)
    if log:replace_member(sc,name,new,nis);logs[name]=log
  add('SCRIPTPACK.DAT',sc)
  assert any(ev==309 and i==938 for i,ev,a in logs['talk03_jp.dat'])
  report['pagination']={'fixed_groups':sum(map(len,logs.values())),'per_table':{k:len(x) for k,x in logs.items()},'reported_event_309':True,'preserves_every_row_and_page_count':True}
  an=bytearray(read('ANMPACK.DAT'));members=dict(nis(an))
  # Remove protruding dark contour pixels from 12 location name rows,
  # preserving existing Spanish letter cores, exact palette and title background.
  b=members['anm7151.dat'];a=atlas(b,0,0);assert (a['w'],a['h'],a['nb'])==(256,512,4)
  q=unsw(a['raw'],a['w'],a['h'],a['nb']);old=q.copy();r=q[64:448];r[r<10]=0
  assert np.array_equal(q[:64],old[:64]) and np.array_equal(q[448:],old[448:])
  new=bytearray(b);new[a['o']:a['o']+len(a['raw'])]=sw(q,4)
  assert atlas(new,0,0)['pals']==a['pals']
  replace_member(an,'anm7151.dat',new,nis)
  report['locations']={'asset':'anm7151.dat','rows':12,'removed_outline_pixels':int(np.count_nonzero(q!=old)),'native_palette_and_background_unchanged':True}
  # Existing CULPABLE graphic spans two sprite rectangles. Align both
  # halves in one global texture coordinate system, centering the full word.
  for name in ('anm9004.lzs','anm9004.dat'):
   b=members[name];raw=dec(b) if name.endswith('.lzs') else b
   a=atlas(raw,0,0);assert a['hdr'][0]==9004
   o=struct.unpack_from('<9I',raw,40);p0=16+o[6]+16;p1=p0+16
   assert struct.unpack_from('<4h',raw,p0)==(-40,0,36,44)
   assert struct.unpack_from('<4h',raw,p1)==(36,0,32,44)
   new=bytearray(raw);struct.pack_into('<h',new,p0,-46);struct.pack_into('<h',new,p1,22)
   assert atlas(new,0,0)['raw']==a['raw']
   packed=base.exact_encode(b,bytes(new)) if name.endswith('.lzs') else new
   replace_member(an,name,packed,nis)
  add('ANMPACK.DAT',an)
  report['guilty']={'assets':['anm9004.dat','anm9004.lzs'],'native_pixels_unchanged':True,'transforms_before':[-40,36],'transforms_after':[-46,22],'seam_gap_removed':8}
  print('Composing',len(edits),'spans',flush=True)
  result=base.compose(v,edits,dst)
  result['A09AE_iso_sha256']=result.pop('A09AA_iso_sha256');result.update(report);result.update({'audio_unchanged':True,'runtime_certified':False})
  dst.with_suffix('.qa.json').write_text(json.dumps(result,indent=2)+'\n')
  print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
