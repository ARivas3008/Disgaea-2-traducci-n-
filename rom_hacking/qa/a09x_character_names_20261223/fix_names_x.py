"""A09X: bounded runtime name/title buffers and legacy display paths.
All text is derived from the private A09W input; no game resources distributed.
"""
from pathlib import Path
import hashlib,struct,json
from fix_panels import Asm,I,R,J
from fit import width
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE='255a94014733ecae7fdb5f83318da97458e85317d67908598532b1641d7a680d'
OFF=0x1bebd4; VA=0x08d4aad4
STRCPY=0x8811670; STRCAT=0x8811560; DRAW=0x88a84e0; FORMAT=0x8811304
TITLE_U=0x8d49000
def build(e,chars):
 assert sha(e)==BASE
 buf=bytearray(e);ph=struct.unpack_from('<I',e,28)[0];cnt=struct.unpack_from('<H',e,44)[0]
 H=[struct.unpack_from('<8I',e,ph+i*32) for i in range(cnt)]
 assert ph==0x1bf000 and cnt==7 and H[-1][2]+H[-1][5]==0x8d4aad4 and not any(e[ph+7*32:ph+8*32])
 def off(va):
  for _,p,v,_,n,*_ in H:
   if v<=va<v+n:return p+va-v
  raise ValueError(hex(va))
 def get(a):return struct.unpack_from('<I',buf,off(a))[0]
 sites={}
 def put(a,w,old):
  assert get(a)==old,(hex(a),hex(get(a)),hex(old))
  struct.pack_into('<I',buf,off(a),w);sites[hex(a)]=hex(w)
 def jal(a,old,new):put(a,J(new,True),J(old,True))
 payload=bytearray();loc={}
 def add(n,b):
  payload.extend(b'\0'*(-len(payload)%4));loc[n]=VA+len(payload);payload.extend(b);return loc[n]
 def a():return Asm(VA+((len(payload)+3)&~3))
 def move(d,s):return R(s,0,d,0,33)
 def ret():return R(31,0,0,0,8)
 def br(a,op,rs,rt,label,delay=0):a.b(op,rs,rt,label);a.emit(delay)
 # Discover all names that do not fit the 21-byte character field.
 names={chars[8+i*246:8+i*246+23].split(b'\0')[0] for i in range((len(chars)-8)//246)}
 long=sorted(t for t in names if len(t)>20);assert len(long)==2 and len({t[:20] for t in long})==2
 rows=[];newtext=None
 for t in long:
  matches=[i for i in range(1683) if e[0x18f000+i*112:0x18f000+(i+1)*112].split(b'\0')[0]==t]
  if matches:id=matches[0]
  else:assert newtext is None;id=1747;newtext=t
  rows.append((t,id))
 assert newtext and width(e,newtext)==130
 nt=add('name_table',b''.join((t[:20]+f'~@{i:04d}@~'.encode()+b'\0').ljust(32,b'\0') for t,i in rows))
 tp=add('new_name_text',newtext+b'\0')
 # Generic bounded copy: a2=max payload bytes. Never consumes half a glyph;
 # stops on unprintable control or invalid SJIS trail, preserves native F0 glyphs.
 q=a();q.emit(move(2,4));q.label('loop');br(q,4,6,0,'end')
 q.emit(I(36,5,8,0),I(11,8,9,32));br(q,5,9,0,'end')
 q.emit(I(9,0,9,127));br(q,4,8,9,'end')
 q.emit(I(11,8,9,0x81));br(q,5,9,0,'single',I(11,8,9,0xa0))
 br(q,5,9,0,'pair',I(11,8,9,0xe0));br(q,5,9,0,'single',I(11,8,9,0xfd));br(q,4,9,0,'end')
 q.label('pair');q.emit(I(11,6,9,2));br(q,5,9,0,'end')
 q.emit(I(36,5,10,1),I(11,10,9,0x40));br(q,5,9,0,'end')
 q.emit(I(11,10,9,0xfd));br(q,4,9,0,'end')
 q.emit(I(9,0,9,127));br(q,4,10,9,'end')
 # Convert the fullwidth Japanese question mark used by locked DLC names
 # to ASCII, without revealing the locked character or deleting real letters.
 q.emit(I(9,0,9,0x81));br(q,5,8,9,'normal_pair',I(9,0,9,0x48))
 br(q,5,10,9,'normal_pair')
 q.emit(I(9,0,8,63),I(40,4,8,0),I(9,5,5,2),I(9,4,4,1));br(q,4,0,0,'loop',I(9,6,6,-2))
 q.label('normal_pair');q.emit(I(40,4,8,0),I(40,4,10,1),I(9,5,5,2),I(9,4,4,2));br(q,4,0,0,'loop',I(9,6,6,-2))
 q.label('single');q.emit(I(40,4,8,0),I(9,4,4,1),I(9,5,5,1));br(q,4,0,0,'loop',I(9,6,6,-1))
 q.label('end');q.emit(I(40,4,0,0),ret(),0)
 copy=add('bounded_copy',q.finish())
 # Prefix lookup, shared by both fields. Existing title table of A09U
 # contains 19 byte prefixes + pad + exactly 8 byte marker. Name uses 20 bytes.
 q=a();q.label('row');q.emit(move(11,5),move(12,8),move(13,10))
 q.label('compare');q.emit(I(36,11,14,0),I(36,12,15,0));br(q,5,14,15,'next',I(9,11,11,1))
 q.emit(I(9,12,12,1),I(9,13,13,-1));br(q,5,13,0,'compare')
 q.emit(J(copy),I(9,8,5,20))
 q.label('next');q.emit(I(9,9,9,-1));br(q,5,9,0,'row',I(9,8,8,32));q.emit(J(copy),0)
 lookup=add('lookup',q.finish())
 for label,t,count,prefix,cap in [('name',nt,2,20,20),('title',0x8d49120,53,19,18)]:
  q=a();q.addr(8,t);q.emit(I(9,0,9,count),I(9,0,10,prefix),J(lookup),I(9,0,6,cap));add(label+'_copy',q.finish())
 # Bounded destination append, used only where original code concatenates
 # text into the fixed name/title itself. Preserve a full field as far as safe.
 q=a();q.emit(move(11,4));q.label('seek');br(q,4,6,0,'done')
 q.emit(I(36,4,8,0));br(q,4,8,0,'append');q.emit(I(9,4,4,1));br(q,4,0,0,'seek',I(9,6,6,-1))
 q.label('done');q.emit(I(40,4,0,0),move(2,11),ret(),0)
 q.label('append');q.emit(J(copy),0)
 append=add('bounded_append',q.finish())
 for n,cap in [('name',20),('title',18)]:
  q=a();q.emit(J(append),I(9,0,6,cap));add(n+'_append',q.finish())
 # Direct draw and sprintf wrappers. Native drawing/formatting is synchronous;
 # keep scratch alive across the call. No global string or glyph filters.
 for typ in ['name','title']:
  q=a();q.emit(I(9,29,29,-112))
  for r,p in [(31,108),(4,64),(5,68),(6,72),(7,76),(8,80),(9,84),(10,88),(11,92),(12,96),(13,100)]:q.emit(I(43,29,r,p))
  q.emit(move(5,8),J(loc[typ+'_copy'],True),I(9,29,4,32))
  for r,p in [(4,64),(5,68),(6,72),(7,76),(9,84),(10,88),(11,92),(12,96),(13,100)]:q.emit(I(35,29,r,p))
  q.emit(J(DRAW,True),I(9,29,8,32),I(35,29,31,108),ret(),I(9,29,29,112))
  add(typ+'_draw',q.finish())
 # All identified sprintf calls with a2 = runtime name (+0x3a8).
 q=a();q.emit(I(9,29,29,-112))
 for r,p in [(31,108),(4,64),(5,68),(6,72),(7,76),(8,80),(9,84),(10,88),(11,92)]:q.emit(I(43,29,r,p))
 for p in range(0,32,4):q.emit(I(35,29,8,112+p),I(43,29,8,p))
 q.emit(move(5,6),J(loc['name_copy'],True),I(9,29,4,32))
 for r,p in [(4,64),(5,68),(7,76),(8,80),(9,84),(10,88),(11,92)]:q.emit(I(35,29,r,p))
 q.emit(J(FORMAT,True),I(9,29,6,32),I(35,29,31,108),ret(),I(9,29,29,112));add('name_format',q.finish())
 # Extend A09W indirect renderer with one additional ID; preserve all previous
 # IDs and failure paths. Native renderer resumes at the same existing entry.
 q=a();q.emit(I(9,0,8,1747));br(q,5,10,8,'invalid');q.addr(9,tp);q.emit(I(9,30,8,8),I(43,29,8,0x240),move(30,9),J(0x8d443a8),0)
 q.label('invalid');q.emit(J(0x8d44634),0);p=add('extra_marker',q.finish());put(0x8d4a940,J(p),J(0x8d44634))
 q=a();q.emit(I(9,0,8,1747));br(q,4,11,8,'special',I(11,11,8,1747));br(q,4,8,0,'invalid');q.emit(J(0x89215c0),R(0,11,11,1,0));q.label('special');q.emit(ret(),I(9,0,2,width(e,newtext)));q.label('invalid');q.emit(J(0x89215e0),0);p=add('extra_width',q.finish())
 put(0x89215b4,J(p),I(11,11,8,1747));put(0x89215b8,0,get(0x89215b8));put(0x89215bc,0,R(0,11,11,1,0))
 # Source or destination identified via exact record field offset and native
 # strcpy/strcat call. Exclude generic unrelated buffers and senator hook W.
 name_w=[0x884eb04,0x884ee18,0x8868464,0x886c86c,0x88a4bf8,0x88a66ac,0x88c07ac,0x88e5aa0,0x89392c4,0x8942a44,0x895a04c]
 title_w=[0x884edec,0x8868484,0x886c87c,0x888ba0c,0x888bd30,0x888bd98,0x888be00,0x8893790,0x88937e4,0x88a54dc,0x88a5504,0x88bb388,0x88c0d3c,0x88c0d58,0x88c5b00,0x88e51c4,0x88e5234,0x88e5260,0x88e561c,0x88e5678,0x88e56a4,0x893ffe4,0x89403c8,0x894058c,0x8940870,0x89432f4,0x8943318,0x894333c,0x895a064]
 name_r=[0x885450c,0x8854618,0x88715fc,0x887160c,0x88720ac,0x88720bc,0x88ba114,0x88ba284,0x890811c,0x89082b4,0x8908e24,0x890ab44,0x890ac84,0x891fe80,0x892692c,0x8930fc4,0x8930ff4,0x89310f0,0x89346c4,0x89346dc,0x8934e0c,0x89391f0]
 title_r=[0x8930fdc]
 for typ,ls in [('name',name_w+name_r),('title',title_w+title_r)]:
  for x in ls:jal(x,STRCPY,loc[typ+'_copy'])
 for typ,ls in [('name',[0x88e521c,0x88e5660]),('title',[0x88e51f0,0x88e5634])]:
  for x in ls:jal(x,STRCAT,loc[typ+'_append'])
 for x in (0x890ac54,0x890ad94):jal(x,STRCAT,0x8d45ac0)
 for typ,ls in [('name',[0x8907d78,0x890a8d8,0x890e608,0x891d660,0x892662c,0x892756c,0x8935bc8]),('title',[0x8907dac,0x890e63c,0x8935c14])]:
  for x in ls:jal(x,DRAW,loc[typ+'_draw'])
 for x in [0x88af0d0,0x88af2ec,0x88af75c,0x88af838,0x88b6fa0,0x88b7200,0x88b76ac,0x88b77e8,0x88ba7e8,0x88ba878,0x8908008,0x8908050,0x890807c,0x89080a4,0x89080cc,0x89080ec,0x890bd48,0x890e2c4,0x891d378,0x891d3a8,0x891d3d0,0x891fcf0,0x89268b0,0x8927cc8,0x8938818]:jal(x,FORMAT,loc['name_format'])
 assert OFF+len(payload)<ph and not any(e[OFF:OFF+len(payload)])
 buf[OFF:OFF+len(payload)]=payload
 struct.pack_into('<II',buf,ph+6*32+16,H[-1][4]+len(payload),H[-1][5]+len(payload))
 return bytes(buf),{'base_elf_sha256':sha(e),'target_elf_sha256':sha(buf),'payload_bytes':len(payload),'payload_va':hex(VA),'fields':{'name':21,'title':19},'long_name_ids':[i for _,i in rows],'new_marker_width':width(e,newtext),'routine_addresses':{k:hex(v) for k,v in loc.items()},'patched_sites':sites,'copy_writes':len(name_w)+len(title_w),'copy_reads':len(name_r)+len(title_r),'draw_calls':10,'format_calls':25,'append_calls':6}
if __name__=='__main__':
 e,r=build(Path('A09W.elf').read_bytes(),Path('char.dat').read_bytes());Path('A09X.elf').write_bytes(e);Path('names_report.json').write_text(json.dumps(r,indent=2)+'\n');print('PASS build',r['payload_bytes'],len(r['patched_sites']),r['target_elf_sha256'])
