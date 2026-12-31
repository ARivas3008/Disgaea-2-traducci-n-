import struct
def width(e,s):
 k=e[0x18a4d0+0x2840:0x18a4d0+0x4840];n=e[0x10e3a4:0x10e4a4]
 w=prev=0;i=0
 while i<len(s):
  x=s[i];i+=1
  if x>=128:
   y=s[i];i+=1
   if x==0xf0 and 0x40<=y<0x5c:idx=y+256;g=y+64
   else:w+=15;prev=0;continue
  else:idx=g=x
  cls=k[idx];advance=(n[g//2]>>((g&1)*4))&15
  pair=(k[512+prev*32+cls//4]>>((cls&3)*2))&3
  w+=advance-pair;prev=cls
 return w
def make_fit(va,e):
 # Scoped fitting entries; preserve all render args. Precomputed native widths
 # for skill, item and unit bank markers avoid redundant disk I/O.
 words=[];labels={};fix=[]
 def emit(x):words.append(x)
 def label(n):labels[n]=len(words)
 def I(op,rs,rt,imm):emit(op<<26|rs<<21|rt<<16|(imm&65535))
 def R(rs,rt,rd,sa,fn):emit(rs<<21|rt<<16|rd<<11|sa<<6|fn)
 def li(rt,x):I(9,0,rt,x)
 def addu(rd,rs,rt):R(rs,rt,rd,0,33)
 def sll(rd,rt,sa):R(0,rt,rd,sa,0)
 def br(op,rs,rt,n):fix.append((len(words),n,'branch'));I(op,rs,rt,0)
 def j(n):fix.append((len(words),n,'jump'));emit(2<<26)
 def jal(addr):emit(3<<26|((addr>>2)&0x3ffffff))
 def nop():emit(0)
 def addr(reg,n):fix.append((len(words),n,'addr'));I(15,0,reg,0);I(13,reg,reg,0)
 def copmove(fmt,rt,fs):emit(17<<26|fmt<<21|rt<<16|fs<<11)
 def fop(fmt,ft,fs,fd,func):emit(17<<26|fmt<<21|ft<<16|fs<<11|fd<<6|func)
 label('item_header')
 # Scope shared renderer only to the two item information pane callers.
 I(35,29,12,76)
 for caller in (0x0891038c,0x08910c1c):
  I(15,0,13,caller>>16);I(13,13,13,caller&65535)
  br(4,12,13,'item_fit');nop()
 # The two inventories use a 150px pane; 8px left origin + 17px icon
 # + 5px margin leave 120px. Only those seven authenticated callers.
 for caller in (0x0894d2e4,0x0895557c,0x089555a0,0x08956b58,0x08958620,0x0893d1e4,0x088d053c):
  I(15,0,13,caller>>16);I(13,13,13,caller&65535)
  br(4,12,13,'list_fit');nop()
 emit(2<<26|((0x088a84e0>>2)&0x3ffffff));nop()
 label('item_fit');j('common');li(12,145)
 label('list_fit');j('common');li(12,120)
 label('wide_fit');j('common');li(12,426)
 label('short_fit');j('common');li(12,330)
 label('common')
 I(9,29,29,-64)
 for reg,o in [(31,60),(4,16),(5,20),(6,24),(7,28),(8,32),(9,36),(10,40),(11,44),(12,48)]:I(43,29,reg,o)
 # identify exact ~@NNNN@~ marker, matching the verified bank ranges
 I(36,8,13,0);li(14,126);br(5,13,14,'direct');li(14,64)
 I(36,8,13,1);br(5,13,14,'direct');nop()
 li(15,0)
 for pos in range(2,6):
  I(36,8,13,pos);I(9,13,13,-48);I(11,13,14,10);br(4,14,0,'direct');nop()
  sll(14,15,3);sll(25,15,1);addu(15,14,25);addu(15,15,13)
 I(36,8,13,6);li(14,64);br(5,13,14,'direct');nop()
 I(36,8,13,7);li(14,126);br(5,13,14,'direct');nop()
 # Exact 10-bit widths for bank IDs 0..198 and 283..1076.
 # The table includes character help, specialists, magic and item fields.
 # Keep the old map helper/table and its allocated region intact.
 I(9,15,13,-283);I(11,13,14,794);br(5,14,0,'lookup');I(9,13,13,199)
 I(11,15,14,199);br(4,14,0,'direct');addu(13,15,0)
 label('lookup');addr(14,'table')
 sll(15,13,3);sll(13,13,1);addu(15,15,13) # bit offset = index*10
 I(12,15,13,7);R(0,15,15,3,2);addu(14,14,15) # shift, byte offset
 I(36,14,2,0);I(36,14,15,1);sll(15,15,8);R(2,15,2,0,37)
 R(13,2,2,0,6);j('scale');I(12,2,2,1023)
 label('direct');addu(4,8,0);jal(0x08912280);nop()
 label('scale');I(35,29,12,48);R(12,2,13,0,43) # sltu t5,t4,v0
 br(4,13,0,'restore');nop()
 copmove(4,12,0);copmove(4,2,2);fop(20,0,0,0,32);fop(20,0,2,2,32);fop(16,2,0,12,3)
 label('restore')
 for reg,o in [(31,60),(4,16),(5,20),(6,24),(7,28),(8,32),(9,36),(10,40),(11,44)]:I(35,29,reg,o)
 emit(2<<26|((0x088a84e0>>2)&0x3ffffff));I(9,29,29,64)
 label('table');table=[width(e,e[0x18f000+i*112:0x18f000+(i+1)*112].split(b'\0')[0]) for i in list(range(199))+list(range(283,1077))]
 assert all(0<=x<1024 for x in table)
 packed=bytearray((len(table)*10+7)//8+1)
 for i,w in enumerate(table):
  off,shift=divmod(i*10,8);v=w<<shift;packed[off]|=v&255;packed[off+1]|=v>>8
 packed.extend(b'\0'*(-len(packed)%4))
 for (word,) in struct.iter_unpack('<I',packed):emit(word)
 
 for i,n,t in fix:
  dest=va+4*labels[n]
  if t=='branch':words[i]|=(labels[n]-i-1)&65535
  elif t=='jump':words[i]|=(dest>>2)&0x3ffffff
  else:words[i]|=dest>>16;words[i+1]|=dest&65535
 return struct.pack('<'+'I'*len(words),*words),{n:va+4*i for n,i in labels.items()},table


