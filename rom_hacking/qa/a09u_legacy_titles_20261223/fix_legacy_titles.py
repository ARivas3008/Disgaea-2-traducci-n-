"""A09U: bounded class-title renderer for legacy saved games.
The input is the user's A09T ELF. No game assets are embedded in this script.
The prefix table is derived at build time from the already-authorized A09T title bank.
"""
from pathlib import Path
import hashlib,struct,collections,json
U32=lambda x:struct.pack('<I',x)
sha=lambda b:hashlib.sha256(b).hexdigest()
BASE_SHA='f78f38647160838f3ccd0345a1c49c1cf89805bb24d8fbb28ba908a2d0501544'
VA=0x08d49000; OFF=0x1bd100; HOOK=0x08d45ac0; HOOK_OFF=0x18ef90
FALLBACK=0x08d44bdc; APPEND=0x08811560; BANK=0x18f000
R={'zero':0,'a0':4,'a1':5,'t0':8,'t1':9,'t2':10,'t3':11,'t4':12,'t5':13,'t6':14,'sp':29,'ra':31}
def I(op,rs,rt,imm):return (op<<26)|(R[rs]<<21)|(R[rt]<<16)|(imm&65535)
def J(op,addr):return op<<26|((addr>>2)&0x3ffffff)
def addu(rd,rs,rt='zero'):return R[rs]<<21|R[rt]<<16|R[rd]<<11|0x21
class Asm:
 def __init__(self):self.words=[];self.labels={};self.fix=[]
 def e(self,*w):self.words.extend(w)
 def label(self,n):assert n not in self.labels;self.labels[n]=len(self.words)
 def br(self,op,rs,rt,n,delay=0):self.fix.append((len(self.words),op,rs,rt,n));self.e(0,delay)
 def finish(self):
  for i,op,rs,rt,n in self.fix:self.words[i]=I(op,rs,rt,self.labels[n]-i-1)
  return b''.join(map(U32,self.words))
def build_payload(e):
 rows={}
 for i,_ in struct.iter_unpack('<HH',e[0x1bf100:0x1bf240]):
  if i<1630:continue
  t=e[BANK+i*112:BANK+(i+1)*112].split(b'\0')[0]
  if len(t)<19:continue
  assert t[:19] not in rows;rows[t[:19]]=i
 assert len(rows)==53 and rows[b'Cazador de demonios']==1669
 # Prefix comparison uses only the fixed 19-byte title field; never touches byte 20.
 a=Asm(); a.e(addu('t0','a1'),I(9,'zero','t1',19));a.label('scan');a.e(I(36,'t0','t2',0));a.br(4,'t2','zero','short',I(9,'t0','t0',1));a.e(I(9,'t1','t1',-1));a.br(5,'t1','zero','scan')
 # Fixed 32-byte table (19 prefix + pad + 8 marker + NUL + pad).
 table_words=len(a.words);a.e(0,0,I(9,'zero','t1',len(rows)))
 a.label('row');a.e(addu('t2','a1'),addu('t3','t0'),I(9,'zero','t4',19))
 a.label('cmp');a.e(I(36,'t2','t5',0),I(36,'t3','t6',0));a.br(5,'t5','t6','next',I(9,'t2','t2',1));a.e(I(9,'t3','t3',1),I(9,'t4','t4',-1));a.br(5,'t4','zero','cmp');a.e(J(2,APPEND),I(9,'t0','a1',20))
 a.label('next');a.e(I(9,'t1','t1',-1));a.br(5,'t1','zero','row',I(9,'t0','t0',32))
 # Unknown legacy 19-byte titles: bounded scratch copy, preserve game record and adjacent metadata.
 a.e(I(9,'sp','sp',-32),I(43,'sp','ra',28),I(43,'sp','zero',20),I(43,'sp','zero',24),addu('t0','sp'),addu('t1','a1'),I(9,'zero','t2',19))
 a.label('copy');a.e(I(36,'t1','t3',0),I(11,'t3','t4',0x81));a.br(5,'t4','zero','single',I(11,'t3','t4',0xa0));a.br(5,'t4','zero','pair',I(11,'t3','t4',0xe0));a.br(5,'t4','zero','single',I(11,'t3','t4',0xfd));a.br(4,'t4','zero','single')
 # The last byte might be a Shift-JIS (including F0 Spanish glyph) lead byte.
 # Do not pass an orphan lead into the original text parser.
 a.label('pair');a.e(I(11,'t2','t4',2));a.br(5,'t4','zero','term');a.e(I(36,'t1','t4',1),I(40,'t0','t3',0),I(40,'t0','t4',1),I(9,'t0','t0',2),I(9,'t1','t1',2),I(9,'t2','t2',-2));a.br(4,'zero','zero','again')
 a.label('single');a.e(I(40,'t0','t3',0),I(9,'t0','t0',1),I(9,'t1','t1',1),I(9,'t2','t2',-1))
 a.label('again');a.br(5,'t2','zero','copy')
 a.label('term');a.e(I(40,'t0','zero',0),J(3,FALLBACK),addu('a1','sp'),I(35,'sp','ra',28),(R['ra']<<21)|8,I(9,'sp','sp',32))
 a.label('short');a.e(J(2,FALLBACK),0)
 table_offset=(len(a.words)*4+15)&~15;table_va=VA+table_offset;a.words[table_words]=I(15,'zero','t0',table_va>>16);a.words[table_words+1]=I(13,'t0','t0',table_va&65535)
 code=a.finish();table=b''.join((prefix+b'\0'+f'~@{i:04d}@~'.encode()+b'\0').ljust(32,b'\0') for prefix,i in sorted(rows.items()))
 return code.ljust(table_offset,b'\0')+table,{'prefix_count':len(rows),'prefix_ids':sorted(rows.values()),'table_offset':table_offset,'code_bytes':len(code),'payload_va':hex(VA),'payload_bytes':len(code.ljust(table_offset,b'\0')+table)}
def build(e0):
 assert sha(e0)==BASE_SHA;payload,report=build_payload(e0);e=bytearray(e0);ph=struct.unpack_from('<I',e,28)[0];n=struct.unpack_from('<H',e,44)[0];assert ph==0x1bf000 and n==6
 assert all(x==0 for x in e[OFF:OFF+len(payload)]) and OFF+len(payload)<ph
 assert not any(e[ph+n*32:ph+(n+1)*32]);assert struct.unpack_from('<II',e,HOOK_OFF)==(0x3c0808d4,0x35085b0c)
 # All three callers supply a1 = character record + 0x3bd, confirmed independently in disassembly.
 for addr in (0x08908138,0x089083c4,0x08908e40):
  o=addr-0x08804000+0x54;assert struct.unpack_from('<I',e,o)[0]==J(3,HOOK);delay=struct.unpack_from('<I',e,o+4)[0];assert delay&0xffff==0x3bd
 e[HOOK_OFF:HOOK_OFF+8]=U32(J(2,VA))+U32(0);e[OFF:OFF+len(payload)]=payload
 struct.pack_into('<8I',e,ph+n*32,1,OFF,VA,0,len(payload),len(payload),5,16);struct.pack_into('<H',e,44,n+1)
 report.update({'old_elf_sha256':sha(e0),'new_elf_sha256':sha(e),'hook_va':hex(HOOK),'hook_file_off':hex(HOOK_OFF),'program_header_count':n+1,'callsites':['0x08908138','0x089083c4','0x08908e40'],'runtime_title_size':19,'nontext_bytes_preserved':True,'legacy_adell_id':1669})
 return bytes(e),payload,report
if __name__=='__main__':
 e,p,r=build(Path('A09T.elf').read_bytes());Path('A09U.elf').write_bytes(e);Path('legacy_payload.bin').write_bytes(p);Path('QA_LEGACY.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
