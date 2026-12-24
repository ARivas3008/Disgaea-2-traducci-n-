"""Execute the actual injected MIPS instructions and native width routine."""
import struct,json,random
from pathlib import Path
D=Path('A09Z.elf').read_bytes();Q=json.loads(Path('QA_static.json').read_text())
ph=struct.unpack_from('<I',D,28)[0];n=struct.unpack_from('<H',D,44)[0]
H=[struct.unpack_from('<8I',D,ph+32*i) for i in range(n)]
FUN={k:int(v,16) for k,v in Q['routines'].items()}
M=0xffffffff
def norm(a,b):
 if a==0x82 and 0x60<=b<=0x79:return b-0x1f
 if a==0x82 and 0x81<=b<=0x9a:return b-0x20
 return None
def rom(a,n):
 for t,p,v,_,z,*_ in H:
  if t==1 and v<=a and a+n<=v+z:return D[p+a-v:p+a-v+n]
 return None
class CPU:
 def __init__(self,pc,regs={},mem={}):
  self.pc=pc;self.r=[0]*32;self.r[31]=0x1234;self.r[29]=0x100000;self.m={};self.pending=None;self.draw=None
  for r,v in regs.items():self.r[r]=v&M
  for a,b in mem.items():self.write(a,b)
 def write(self,a,b):
  for i,x in enumerate(b):self.m[a+i]=x
 def rd(self,a,n):
  b=rom(a,n)
  return int.from_bytes(bytes(self.m.get(a+i,b[i] if b is not None else 0) for i in range(n)),'little')
 def run(self,stops):
  for _ in range(4000):
   p=self.pc
   if p in stops:return p
   if p==0x088a7bec:
    self.draw=tuple(self.r[4:10]);self.pc=self.r[31];continue
   w=self.rd(p,4);o=w>>26;s=w>>21&31;t=w>>16&31;d=w>>11&31;sh=w>>6&31;f=w&63;u=w&65535;si=u-65536 if u&32768 else u
   a,b=self.r[s],self.r[t];tar=None;skip=False
   if o==0:
    if f==0:self.r[d]=(b<<sh)&M
    elif f==2:self.r[d]=b>>sh
    elif f==6:self.r[d]=b>>(a&31)
    elif f==33:self.r[d]=(a+b)&M
    elif f==35:self.r[d]=(a-b)&M
    elif f==36:self.r[d]=a&b
    elif f==37:self.r[d]=a|b
    elif f==43:self.r[d]=int(a<b)
    elif f==8:tar=a
    else:raise AssertionError((hex(p),hex(w)))
   elif o in (2,3):
    tar=(p+4)&0xf0000000|(w&0x3ffffff)<<2
    if o==3:self.r[31]=p+8
   elif o in (4,5,0x14,0x15):
    taken=(a==b)==(o in (4,0x14))
    if taken:tar=p+4+si*4
    elif o in (0x14,0x15):skip=True
   elif o==9:self.r[t]=(a+si)&M
   elif o==11:self.r[t]=int(a<(si&M))
   elif o==12:self.r[t]=a&u
   elif o==13:self.r[t]=a|u
   elif o==14:self.r[t]=a^u
   elif o==15:self.r[t]=u<<16
   elif o in (35,36,37):self.r[t]=self.rd((a+si)&M,{35:4,36:1,37:2}[o])
   elif o in (40,41,43):
    n={40:1,41:2,43:4}[o];self.write((a+si)&M,(b&((1<<(8*n))-1)).to_bytes(n,'little'))
   else:raise AssertionError((hex(p),hex(w),o))
   self.r[0]=0
   if self.pending is not None:
    assert tar is None and not skip
    self.pc=self.pending;self.pending=None
   else:
    self.pc=p+(8 if skip else 4);self.pending=tar
  raise AssertionError(('timeout',hex(self.pc)))
def width(b):
 c=CPU(0x08912280,{4:0x300000}, {0x300000:b+b'\0'});assert c.run({0x1234})==0x1234;return c.r[2]
def enc(s):return ''.join(chr(ord(x)+0xfee0) if x.isascii() and x.isalpha() else x for x in s).encode('shift_jis')
counts={'render':0,'measure':0,'kerning':0}
# Every possible encoded pair, including invalid trails, must map only 52 letters.
for lead in range(256):
 for trail in range(256):
  val=norm(lead,trail);b=bytes((lead,trail,0))
  c=CPU(FUN['render_fullwidth_latin'],{18:lead,30:0x300000},{0x300000:b,0x08c55bc8:struct.pack('<I',0x310000),0x310002:b'\x00\x0c'})
  # override physical RAM data in original BSS via test memory
  assert c.run({0x8d44638})==0x8d44638 and c.r[18]==(val if val is not None else lead) and c.r[30]==0x300001+(val is not None),(lead,trail,c.r[18]);counts['render']+=1
  c=CPU(FUN['measure_fullwidth_latin'],{8:lead,9:trail})
  target=c.run({0x89122e4,0x89122d4,0x891233c})
  assert target==(0x89122e4 if val is not None else 0x89122d4 if lead==0xf0 else 0x891233c)
  assert val is None or (c.r[8],c.r[10])==(val,val);counts['measure']+=1
  c=CPU(FUN['kerning_fullwidth_latin'],{30:0x300000},{0x300000:b})
  assert c.run({0x8d437a8})==0x8d437a8 and c.r[10]==(val if val is not None else lead);counts['kerning']+=1
# No wide glyph conversion outside the same FontB condition.
for trail in range(256):
 c=CPU(FUN['render_fullwidth_latin'],{18:0x82,30:0x300000},{0x300000:bytes((0x82,trail,0)),0x08c55bc8:struct.pack('<I',0x310000),0x310002:b'\x00\x10'})
 assert c.run({0x8d44638})==0x8d44638 and c.r[18]==0x82 and c.r[30]==0x300001
# Native measured widths and cursor positions for representative combinations.
rng=random.Random(23)
examples=['Adell','Rozalin','IIIIIIII','WWWWWWWW','AVATAR','Alba','Mariana','Ana','Smith','Zed','AあB','Ab１２','']
examples+=[''.join(rng.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz') for _ in range(rng.randrange(1,9))) for _ in range(250)]
rows=[]
for name in examples:
 wide=enc(name)
 expected=width(name.encode('shift_jis'))
 actual=width(wide)
 assert expected==actual,(name,expected,actual)
 for idx in range(min(len(wide)//2+1,8)):
  pref=wide[:idx*2]
  p=width(pref);cell=wide[idx*2:idx*2+2]
  sz=width(pref+cell)-p if cell else 8
  c=CPU(FUN['editor_cursor'],{4:122+15*idx,5:17,6:0xbef8,7:15,8:14,9:0x111111},{0x08d316fc:struct.pack('<I',idx),0x08d322fc:wide.ljust(32,b'\0')})
  assert c.run({0x1234})==0x1234
  assert c.draw==(122+p,17,0xbef8,sz or 8,14,0x111111),(name,idx,c.draw,p,sz)
  assert c.r[29]==0x100000
  assert bytes(c.rd(0x08d322fc+i,1) for i in range(len(wide)))==wide
 if len(rows)<13:rows.append({'sample':name,'old_width_px':15*(len(wide)//2),'new_width_px':actual,'ascii_reference_px':expected})
print('PASS',counts,rows)
Path('QA_spacing.json').write_text(json.dumps({'exhaustive_cases':counts,'other_font_all_256_trails_unchanged':True,'native_width_and_cursor_strings':len(examples),'example_widths':rows,'raw_buffer_unchanged':True,'scope':'52 Latin letters; kana, punctuation, fullwidth digits and existing F0 accent encoding untouched'},ensure_ascii=False,indent=2)+'\n')
