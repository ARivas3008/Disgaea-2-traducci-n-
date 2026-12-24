"""A09Z: display fullwidth Latin letters with existing proportional FontB metrics.
Preserve raw Japanese 2-byte editor cells and all saved names. Update matching
width measurement and lookahead kerning, and replace only the editor cursor.
"""
import hashlib,struct
from pathlib import Path
BASE='13c63c65f0229e50912ca6efeb2ddbe4aaf1a8572fb6f5682ffc81a55403b902'
def sha(b):return hashlib.sha256(b).hexdigest()
def I(o,s,t,v):return o<<26|s<<21|t<<16|(v&65535)
def R(s,t,d,n,f):return s<<21|t<<16|d<<11|n<<6|f
def J(v,link=False):return (3 if link else 2)<<26|((v>>2)&0x3ffffff)
def move(d,s):return R(s,0,d,0,33)
def li(r,v):return I(9,0,r,v)
def ret():return R(31,0,0,0,8)
class Asm:
 def __init__(self,v):self.va=v;self.w=[];self.labels={};self.br=[]
 def e(self,*x):self.w.extend(x)
 def l(self,x):self.labels[x]=len(self.w)
 def b(self,o,s,t,x,delay=0):
  self.br.append((len(self.w),x));self.e(I(o,s,t,0),delay)
 def addr(self,r,v):self.e(I(15,0,r,v>>16),I(13,r,r,v&65535))
 def finish(self):
  for i,x in self.br:self.w[i]|=(self.labels[x]-i-1)&65535
  return struct.pack('<%dI'%len(self.w),*self.w)
def mapping(a,lead,trail,tmp,out,fail,success,prefix):
 # Exact fullwidth A-Z/a-z; all other encoded characters unchanged.
 a.e(li(tmp,0x82));a.b(5,lead,tmp,fail)
 a.e(I(9,trail,tmp,-0x60),I(11,tmp,tmp,26))
 a.b(5,tmp,0,prefix+'upper')
 a.e(I(9,trail,tmp,-0x81),I(11,tmp,tmp,26))
 a.b(4,tmp,0,fail)
 a.b(4,0,0,success,I(9,trail,out,-0x20))
 a.l(prefix+'upper');a.b(4,0,0,success,I(9,trail,out,-0x1f))
def build(e):
 assert sha(e)==BASE
 o=bytearray(e);ph=struct.unpack_from('<I',e,28)[0];n=struct.unpack_from('<H',e,44)[0]
 H=[struct.unpack_from('<8I',e,ph+i*32) for i in range(n)]
 assert n==7 and H[-1][2]+H[-1][5]==0x08d4aebc
 off0=0x1bf240;va0=(H[-1][2]+H[-1][5]+15)&~15;assert va0==0x08d4aec0 and not any(e[ph+n*32:ph+(n+1)*32])
 payload=bytearray();sites={};labels={}
 def off(v):
  return next(p+v-a for t,p,a,_,n,*_ in H if t==1 and a<=v<a+n)
 def put(v,new,old):
  p=off(v);assert struct.unpack_from('<I',e,p)[0]==old,(hex(v),hex(struct.unpack_from('<I',e,p)[0]),hex(old))
  struct.pack_into('<I',o,p,new);sites[hex(v)]={'before':hex(old),'after':hex(new)}
 def start():return Asm(va0+len(payload))
 def append(n,a):labels[n]=a.va;payload.extend(a.finish());return a.va
 # 1) Display: preserve source bytes and parse pointer, remap only proportional FontB.
 # The A09W/A09X marker resolver has already resolved marker IDs here.
 a=start();a.e(li(8,0x82));a.b(5,18,8,'end')
 a.addr(8,0x08c55bc8);a.e(I(35,8,8,0));a.b(4,8,0,'end')
 a.e(I(37,8,9,2),li(8,0xc00));a.b(5,9,8,'end')
 a.e(I(36,30,9,1))
 mapping(a,18,9,8,18,'end','mapped','r')
 a.l('mapped');a.e(I(9,30,30,1))
 a.l('end');a.e(I(9,30,30,1),J(0x08d44638),0)
 r=append('render_fullwidth_latin',a)
 # Replace two instructions; second is restored by jump to original +4.
 put(0x08d44634,J(r),0x27de0001)
 # Original delay slot 0x8d44638 is harmless (restore t0) and is re-executed.
 # 2) Proportional measurement: t0=lead, t1=trail; t2=index.
 a=start();mapping(a,8,9,11,8,'original','mapped','w')
 a.l('mapped');a.e(J(0x089122e4),move(10,8))
 a.l('original');a.e(li(11,0xf0))
 a.b(5,8,11,'wide',I(9,9,10,0x40))
 a.e(J(0x089122d4),0);a.l('wide');a.e(J(0x0891233c),0)
 w=append('measure_fullwidth_latin',a)
 put(0x089122c8,J(w),0x240b00f0)
 # The original branch is implemented in the helper, never as a delay slot.
 put(0x089122cc,0,0x150b001b)
 # 3) Kerning lookahead: already FontB-scoped by original routine.
 a=start();a.e(I(36,30,10,0),li(8,0x82));a.b(5,10,8,'end')
 a.e(I(36,30,11,1));mapping(a,10,11,8,10,'end','end','k')
 a.l('end');a.e(J(0x08d437a8),li(8,0xf0))
 k=append('kerning_fullwidth_latin',a)
 put(0x08d437a0,J(k),0x93ca0000)
 put(0x08d437a4,0,0x240800f0)
 # 4) Editor's cursor. The original rectangle starts at base+15*index.
 # Measure raw prefix (same updated width function). No write to the buffer.
 a=start();a.e(I(9,29,29,-80))
 for reg,p in [(31,76),(4,40),(5,44),(6,48),(7,52),(8,56),(9,60)]:a.e(I(43,29,reg,p))
 a.addr(10,0x08d316fc);a.e(I(35,10,10,0),I(11,10,11,8));a.b(5,11,0,'idxok')
 a.e(li(10,7));a.l('idxok');a.e(I(43,29,10,64))
 a.addr(8,0x08d322fc);a.e(move(9,29),move(11,10))
 a.l('loop');a.b(4,11,0,'prefixdone')
 a.e(I(37,8,12,0));a.b(5,12,0,'copy');a.e(li(12,0x4081))
 a.l('copy');a.e(I(41,9,12,0),I(9,8,8,2),I(9,9,9,2),I(9,11,11,-1));a.b(4,0,0,'loop')
 a.l('prefixdone');a.e(I(41,9,0,0),I(43,29,8,68),I(43,29,9,72),J(0x08912280,True),move(4,29),I(43,29,2,36))
 # Measure next full cell; if empty, use an 8px insertion cursor.
 a.e(I(35,29,8,68),I(35,29,9,72),I(37,8,10,0));a.b(4,10,0,'empty')
 a.e(I(41,9,10,0),I(41,9,0,2),J(0x08912280,True),move(4,29),I(35,29,10,36),R(2,10,7,0,35),I(11,7,11,1))
 a.b(4,11,0,'widthok');a.l('empty');a.e(li(7,8));a.l('widthok')
 # Correct origin and restore original draw registers. Width in a3.
 a.e(I(35,29,10,64),R(0,10,11,4,0),R(11,10,11,0,35),I(35,29,4,40),R(4,11,4,0,35),I(35,29,10,36),R(4,10,4,0,33))
 for reg,p in [(5,44),(6,48),(8,56),(9,60)]:a.e(I(35,29,reg,p))
 a.e(J(0x088a7bec,True),0,I(35,29,31,76),ret(),I(9,29,29,80))
 c=append('editor_cursor',a)
 put(0x0892d2d4,J(c,True),J(0x088a7bec,True))
 # Extend last executable segment; update A09Y's heap bound coherently.
 end=va0+len(payload);endoff=off0+len(payload)
 assert endoff<=0x1c0000 and not any(e[off0:endoff])
 o[off0:endoff]=payload
 struct.pack_into('<8I',o,ph+7*32,1,off0,va0,0,len(payload),len(payload),5,16)
 struct.pack_into('<H',o,44,8)
 assert ((end+4095)&~4095)-((H[-1][2]+H[-1][5]+4095)&~4095)<=4096
 put(0x08814008,0x3c020000|((end+0x8000)>>16),0x3c0208d5)
 put(0x0881400c,0x24420000|(end&65535),0x2442aebc)
 return bytes(o),{'base_elf_sha256':sha(e),'target_elf_sha256':sha(o),'payload_bytes':len(payload),'old_end':hex(H[-1][2]+H[-1][5]),'new_end':hex(end),'old_aligned_end':hex((va0+4095)&~4095),'new_aligned_end':hex((end+4095)&~4095),'routines':{k:hex(v) for k,v in labels.items()},'sites':sites,'raw_save_format_unchanged':True,'mapped_codepoints':52,'unmapped_codepoints':65536-52,'font_assets_unchanged':True}
if __name__=='__main__':
 import json
 e,r=build(Path('A09Y.elf').read_bytes());Path('A09Z.elf').write_bytes(e);Path('QA_static.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
