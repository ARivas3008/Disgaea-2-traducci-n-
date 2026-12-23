"""A09W scoped native UI fixes: senator storage and layout, two item-result renderers.
No extraction/distribution of game art. Requires the user's exact private A09V ELF.
"""
import struct,hashlib,json
from pathlib import Path
from fit import width
SHA='fc690c3c08700adbaf750eccffe2d7e6dacb2480058821941df448e5e6b75153'
N=1683;NS=64;BANK=0x18f000
def sha(b):return hashlib.sha256(b).hexdigest()
def I(op,rs,rt,n):return op<<26|rs<<21|rt<<16|(n&65535)
def R(rs,rt,rd,s,f):return rs<<21|rt<<16|rd<<11|s<<6|f
def J(a,link=False):return (3 if link else 2)<<26|((a>>2)&0x3ffffff)
class Asm:
 def __init__(self,va):self.va=va;self.w=[];self.labels={};self.br=[]
 def emit(self,*w):self.w.extend(w)
 def label(self,s):self.labels[s]=len(self.w)
 def b(self,op,rs,rt,label):self.br.append((len(self.w),label));self.emit(I(op,rs,rt,0))
 def addr(self,r,a):self.emit(I(15,0,r,a>>16),I(13,r,r,a&65535))
 def finish(self):
  for i,l in self.br:self.w[i]|=(self.labels[l]-i-1)&65535
  return struct.pack('<%dI'%len(self.w),*self.w)
def build(e,sen,db):
 assert sha(e)==SHA
 assert len(sen)==4112 and struct.unpack_from('<II',sen)==(64,64)
 ph=struct.unpack_from('<I',e,28)[0];cnt=struct.unpack_from('<H',e,44)[0]
 headers=[struct.unpack_from('<8I',e,ph+32*i) for i in range(cnt)];assert cnt==7 and headers[-1][1:]==(0x1bd100,0x8d49000,0,0x14e6,0x14e6,5,16)
 last=headers[-1];endfile=last[1]+last[4];endva=last[2]+last[5]
 o=bytearray(e);changes=[]
 def off(a):
  for t,p,v,_,n,*_ in headers:
   if t==1 and v<=a<v+n:return p+a-v
  raise ValueError(hex(a))
 def get(a):return struct.unpack_from('<I',o,off(a))[0]
 def put(a,w,old=None):
  if old is not None:assert get(a)==old,(hex(a),hex(get(a)),hex(old))
  struct.pack_into('<I',o,off(a),w);changes.append(hex(a))
 def imm(a,old,new,reg):
  put(a,I(9,0,reg,new),I(9,0,reg,old))
 def jal(a,old,new):put(a,J(new,True),J(old,True))
 def append(b,align=4):
  nonlocal endfile,endva
  n=(-endfile)%align;endfile+=n;endva+=n
  va=endva;assert endfile+len(b)<ph and not any(e[endfile:endfile+len(b)])
  o[endfile:endfile+len(b)]=b;endfile+=len(b);endva+=len(b)
  return va
 # Width rows extend the previous table exactly; 64 new IDs for senator fields.
 names=[sen[9+i*64:9+i*64+24].split(b'\0')[0] for i in range(NS)]
 full=[e[BANK+int(s[2:6])*112:BANK+(int(s[2:6])+1)*112].split(b'\0')[0] if s.startswith(b'~@') else s for s in names]
 ws=[width(e,s) for s in full];assert max(ws)==262
 assert endva==0x8d497c0+2*N
 append(struct.pack('<64H',*ws),2)
 put(0x89215b4,I(11,11,8,N+NS),I(11,11,8,N))
 markers=b''.join((s if s.startswith(b'~@') else ('~@%04d@~'%(N+i)).encode()).ljust(12,b'\0') for i,s in enumerate(names))
 table=append(markers)
 # Copy routine uses table index from source pointer; 8-byte markers are always
 # terminated before the 0x1f attribute, including legacy long names.
 # a0=destination, a1=original senator.dat name.
 def copy_code(va,legacy):
  a=Asm(va)
  if legacy:
   a.addr(8,0x8cb1d66);a.emit(R(5,8,9,0,35),I(12,9,10,31));a.b(5,10,0,'fallback');a.emit(R(0,9,9,5,2))
  else:
   a.addr(8,0x8ce519c);a.emit(I(35,8,8,0),I(9,8,8,1),R(5,8,9,0,35),I(12,9,10,63));a.b(5,10,0,'fallback');a.emit(R(0,9,9,6,2))
  a.emit(I(11,9,10,NS));a.b(4,10,0,'fallback');a.emit(R(0,9,10,3,0),R(0,9,9,2,0),R(9,10,9,0,33));a.addr(5,table);a.emit(R(5,9,5,0,33))
  a.label('fallback');a.emit(J(0x8811670),0);return a.finish()
 c=append(copy_code((endva+3)&~3,False));jal(0x8854b1c,0x8811670,c)
 c2=append(copy_code((endva+3)&~3,True));jal(0x8943284,0x8811670,c2)
 # Extend renderer only after validation of marker syntax. Original IDs go
 # through unchanged. Resident senator source is the native loaded table.
 va=(endva+3)&~3;a=Asm(va)
 a.emit(I(11,10,8,N));a.b(5,8,0,'old');a.emit(I(9,10,8,-N),I(11,8,9,NS));a.b(4,9,0,'invalid');a.emit(R(0,8,8,6,0))
 a.addr(9,0x8ce519c);a.emit(I(35,9,9,0));a.b(4,9,0,'invalid');a.emit(0,R(9,8,9,0,33),I(9,9,9,1),I(9,30,8,8),I(43,29,8,0x240),R(9,0,30,0,33),J(0x8d443a8),0)
 a.label('old');a.emit(J(0x8d444b8),0)
 a.label('invalid');a.emit(J(0x8d44634),0)
 renderer=append(a.finish());put(0x8d444ac,J(renderer),I(11,10,8,N));put(0x8d444b0,0);assert get(0x8d444b4)==0
 # Scoped draw of senator list: resolve original name independently of old
 # saves, measure the real text and only horizontally fit if >220px.
 va=(endva+3)&~3;a=Asm(va)
 a.emit(I(9,29,29,-64))
 for r,p in [(31,60),(4,16),(5,20),(6,24),(7,28),(8,32),(9,36),(10,40)]:a.emit(I(43,29,r,p))
 a.emit(I(57,29,12,44),I(57,29,13,48))
 a.addr(11,0x8cb1d66);a.emit(R(8,11,12,0,35),I(12,12,13,31));a.b(5,13,0,'measure');a.emit(R(0,12,12,5,2),I(11,12,13,NS));a.b(4,13,0,'measure');a.emit(R(0,12,12,6,0))
 a.addr(11,0x8ce519c);a.emit(I(35,11,11,0));a.b(4,11,0,'measure');a.emit(0,R(11,12,8,0,33),I(9,8,8,1),I(43,29,8,32))
 a.label('measure');a.emit(R(8,0,4,0,33),J(0x8921530,True),0,I(9,0,11,220),R(11,2,12,0,43));a.b(4,12,0,'restore');a.emit(0,I(9,0,11,220))
 # f12=220/real_width, f13 original. COP1 mtc1, cvt.s.w, div.s.
 a.emit(17<<26|4<<21|11<<16|0<<11,17<<26|4<<21|2<<16|2<<11,
        17<<26|20<<21|0<<11|0<<6|32,17<<26|20<<21|2<<11|2<<6|32,
        17<<26|16<<21|2<<16|0<<11|12<<6|3,I(57,29,12,44))
 a.label('restore')
 for r,p in [(31,60),(4,16),(5,20),(6,24),(7,28),(8,32),(9,36),(10,40)]:a.emit(I(35,29,r,p))
 a.emit(I(49,29,12,44),I(49,29,13,48),J(0x88a84e0),I(9,29,29,64))
 fit=append(a.finish());jal(0x8937e2c,0x88a84e0,fit)
 # Left frame 192->294, numeric column 175->277. Right frame 136->156,
 # x325->320, label/cursor x333->328; preserve vertical layout & input.
 for p,r,old,new in [(0x8937bbc,7,192,294),(0x8937bdc,7,186,288),(0x8937d24,6,175,277),(0x8937e78,4,175,277),(0x8937e98,4,175,277),(0x8937ebc,4,175,277),(0x8937f34,6,192,294),
 (0x8937f78,4,325,320),(0x8937f88,7,136,156),(0x8937fa0,4,329,324),
 (0x8937fdc,4,333,328),(0x8937fe8,7,120,140),(0x893801c,4,333,328),(0x8938028,7,120,140),(0x893805c,4,333,328),(0x8938068,7,120,140),
 (0x8938078,4,325,320),(0x8938084,7,136,156),(0x89380ac,4,333,328),(0x8938104,4,333,328),(0x8938144,4,333,328),(0x893817c,4,333,328)]:imm(p,old,new,r)
 # Clone pair renderer, change only number-width calculation to native
 # proportional helper. Only two result paths and senator detail use it.
 base=bytearray(e[off(0x8912438):off(0x89124ec)]);assert len(base)==180
 assert struct.unpack_from('<I',base,0x58)[0]==J(0x8912214,True)
 struct.pack_into('<I',base,0x58,J(0x8921530,True))
 pair=append(base)
 for p in (0x8937ff0,0x8938030,0x8938070):jal(p,0x8912438,pair)
 # Item-world results two identical routines (base and alternate view).
 # 272px panel, x19..291; label x28, values right edge x282.
 for shift in (0,0x6e7d8):
  for p,r,old,new in [(0x884ffc4,7,226,272),(0x884ffdc,7,226,272),(0x8850000,4,57,79),
    (0x885004c,4,42,28),(0x8850058,7,180,254),(0x88500b0,4,42,28),(0x88500bc,7,180,254),(0x8850108,4,42,28),(0x8850110,7,180,254),
    (0x8850168,4,42,28),(0x8850170,7,180,254),(0x88501b8,4,42,28),(0x88501c0,7,180,254),(0x8850208,4,42,28),(0x8850210,7,180,254),(0x8850294,4,72,28),(0x885029c,7,150,254)]:
   # First frame setup differs in ordering between modes.
   if shift and p==0x884ffc4:p=0x884ffc0
   imm(p+shift,old,new,r)
  for p in (0x8850060,0x88500c4,0x8850118,0x8850178,0x88501c8,0x8850218,0x88502a4):jal(p+shift,0x8912438,pair)
 struct.pack_into('<II',o,ph+6*32+16,endfile-last[1],endva-last[2])
 assert len(o)==len(e)
 import re
 txt=[m.group() for m in re.finditer(rb'[^\x00]+',db[8:])];assert len(txt)==1105
 labels={i:width(e,txt[i]) for i in list(range(84,92))+[602,603,604]}
 assert 28+labels[91]+width(e,b'100%')<=282-4
 assert 328+labels[604]<=476
 report={'base_elf_sha256':sha(e),'target_elf_sha256':sha(o),'new_marker_ids':[N,N+NS-1],'senators':64,'names_over_220px':sum(w>220 for w in ws),'max_name_px':max(ws),'marker_table_va':hex(table),'senator_copy_va':hex(c),'legacy_copy_va':hex(c2),'renderer_dispatch_va':hex(renderer),'senator_draw_va':hex(fit),'pair_draw_va':hex(pair),'item_frame':[19,291],'item_labels_x':28,'item_value_right':282,'senator_frame':[19,313],'senator_name_limit':220,'senator_value_x':277,'sort_frame':[320,476],'sort_text_x':328,'label_widths':labels,'patched_sites':changes,'segment_file_end':hex(endfile),'segment_va_end':hex(endva)}
 return bytes(o),report
if __name__=='__main__':
 e=Path('A09V.elf').read_bytes();o,r=build(e,Path('senator.dat').read_bytes(),Path('InProgramTxtDB.dat').read_bytes());Path('A09W.elf').write_bytes(o);Path('panels_report.json').write_text(json.dumps(r,indent=2));print(r)
