#!/usr/bin/env python3
"""Move the RC canonical resident bank to the EBOOT file tail. Bounded per-context reads.
Diagnostic only. Requires exact mass ISO and RC05 ELF; no original game distributed.
"""
import argparse,struct,hashlib,pathlib,shutil,json
P=pathlib.Path
sha=lambda b:hashlib.sha256(b).hexdigest()
def fsha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
R={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def I(op,rt,rs,imm):return op<<26|R[rs]<<21|R[rt]<<16|(imm&65535)
def A(fn,rd,rs='zero',rt='zero'):return R[rs]<<21|R[rt]<<16|R[rd]<<11|fn
def shift(rd,rt,s):return R[rt]<<16|R[rd]<<11|s<<6
def J(addr,op=2):return op<<26|((addr>>2)&0x3ffffff)
def build(src,out,expected_iso="5f7e536aede17171c2c72bf58977ca5619432c3075fd3bb2921c66329b88e643",expected_elf="9e8825325128a59c5967e55f115a7ae0d277fd5d0e59fdfe53a8b1ceb92f6299",row_count=2817):
 need(fsha(src)==expected_iso,'mass input hash')
 need(not out.exists(),'new output required')
 with src.open('rb') as f:
  f.seek(49304+2);lba=struct.unpack('<I',f.read(4))[0];f.seek(49304+10);size=struct.unpack('<I',f.read(4))[0];f.seek(lba*2048);elf=f.read(size)
 need(sha(elf)==expected_elf,'mass ELF')
 ph=struct.unpack_from('<I',elf,28)[0];typ,fo,va,pa,fs,ms,fl,al=struct.unpack_from('<8I',elf,ph+32);n=row_count;need(0<n<32767 and struct.unpack_from('<I',elf,fo+72+548)[0]==(0x2d090000|n),'Bank count instruction');table=0x08d3fca0;state=0x08d3fbe0;off=lambda a:fo+a-va
 rows=[]
 for i in range(n):
  a,b=struct.unpack_from('<II',elf,off(table)+8*i);raw=elf[off(a)-3:off(b)+1];need(raw[:3]==b'\x01\x7f\x1d' and raw[-1:]==b'\0' and len(raw)<=128 and b'\0' not in raw[:-1],'row format');rows.append(raw.ljust(128,b'\0'))
 bank=b''.join(rows);a=bytearray(elf[:off(table)]);need(len(a)-fo==1184,'prefix')
 # Locate unique instructions in loaded hook.
 def locate(words):
  b=struct.pack('<'+'I'*len(words),*words);start=a.find(b,fo);need(start>=fo and a.find(b,start+1)<0,'unique hook sequence');return start
 site=locate([shift('t0','t0',3),I(15,'t1','zero',table>>16),I(13,'t1','t1',table&65535),A(33,'t0','t0','t1'),I(35,'t4','t0',0),I(35,'t5','t0',4)])
 a[site:site+24]=struct.pack('<6I',A(33,'t4','t0'),0,0,0,0,0)
 found=locate([I(43,'s2','t1',0),I(9,'t0','a1',6),I(43,'t0','t1',4),I(43,'t5','t1',8)])
 # Keep original slot pointer and resume semantics; new code reads the row, then resumes existing stores.
 routine=table;code=[];labels={};fix=[]
 def e(w):code.append(w)
 def label(s):labels[s]=routine+4*len(code)
 def branch(op,rs,rt,s):fix.append((len(code),op,rs,rt,s));e(0);e(0)
 def li(r,x):e(I(15,r,'zero',x>>16));e(I(13,r,r,x&65535))
 def mov(d,s):e(A(33,d,s))
 def call(addr):e(J(addr,3));e(0)
 # Preserve all caller volatile registers and HI/LO across PSP I/O syscalls.
 regs='at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 t8 t9 ra'.split();frame=112
 e(I(9,'sp','sp',-frame))
 for j,r in enumerate(regs):e(I(43,r,'sp',4*j))
 e(A(16,'t0'));e(I(43,'t0','sp',72));e(A(18,'t0'));e(I(43,'t0','sp',76))
 # state slot t1; row id t4. Reserve slot and calculate unique scratch buffer.
 e(I(43,'s2','t1',0));li('t0',state);e(A(35,'t0','t1','t0'));e(I(9,'t2','zero',12));e(A(27,'zero','t0','t2'));e(A(18,'t0'));e(shift('t0','t0',7));buf_pos=len(code);li('t2',0);e(A(33,'t0','t0','t2'));e(I(43,'t0','sp',80))
 # Open EBOOT file and seek to fixed row position; PSP 64-bit seek ABI mirrors original wrapper.
 path_pos=len(code);li('a0',0);e(I(9,'a1','zero',1));mov('a2','zero');call(0x08964af0);branch(1,'v0','zero','fail') # bltz
 e(I(43,'v0','sp',84));mov('a0','v0');e(I(35,'t4','sp',44));e(shift('a2','t4',7));li('t0',0x1c0000);e(A(33,'a2','a2','t0'));mov('a3','zero');mov('a1','zero');mov('t0','zero');call(0x08964af8);branch(1,'v0','zero','close_fail')
 e(I(35,'a0','sp',84));e(I(35,'a1','sp',80));e(I(9,'a2','zero',128));call(0x08964aa8);e(I(43,'v0','sp',88));e(I(35,'a0','sp',84));call(0x08964ac0);e(I(35,'t0','sp',88));e(I(9,'t1','zero',128));branch(5,'t0','t1','fail')
 # Verify marker and bounded NUL; if read fails, put visible ASCII '?' in row rather than dereference arbitrary memory.
 e(I(35,'t0','sp',80));e(I(36,'t1','t0',0));e(I(9,'t2','zero',1));branch(5,'t1','t2','fail');e(I(36,'t1','t0',1));e(I(9,'t2','zero',127));branch(5,'t1','t2','fail');e(I(36,'t1','t0',2));e(I(9,'t2','zero',29));branch(5,'t1','t2','fail')
 e(I(9,'t4','t0',3));mov('t5','t4');e(I(9,'t2','zero',125));label('scan');e(I(36,'t1','t5',0));branch(4,'t1','zero','finish');e(I(9,'t5','t5',1));e(I(9,'t2','t2',-1));branch(5,'t2','zero','scan');branch(4,'zero','zero','fail')
 label('close_fail');e(I(35,'a0','sp',84));call(0x08964ac0)
 label('fail');e(I(35,'t0','sp',80));li('t1',0x3f1d7f01);e(I(43,'t1','t0',0));e(I(40,'zero','t0',4));e(I(9,'t4','t0',3));e(I(9,'t5','t0',4));err_pos=len(code);li('t0',0);e(I(35,'t1','t0',0));e(I(9,'t1','t1',1));e(I(43,'t1','t0',0))
 label('finish');e(I(43,'t4','sp',44));e(I(43,'t5','sp',48));e(I(35,'t0','sp',72));e(A(17,'zero','t0'));e(I(35,'t0','sp',76));e(A(19,'zero','t0'))
 for j,r in enumerate(regs):e(I(35,r,'sp',4*j))
 e(I(9,'sp','sp',frame));e(J(va+found-fo));e(0)
 # Reserve original found site as trampoline, resume at original stores via copied instructions.
 # Jump to routine; continuation runs 2 overwritten instructions then jumps back.
 cont=routine+4*len(code);code[-2]=J(cont);e(I(43,'s2','t1',0));e(I(9,'t0','a1',6));e(J(va+found-fo+8));e(0)
 a[found:found+8]=struct.pack('<II',J(routine),0)
 path=b'disc0:/PSP_GAME/SYSDIR/EBOOT.BIN\0';pathaddr=routine+4*len(code);bufaddr=(pathaddr+len(path)+15)&~15;erraddr=bufaddr+16*128
 for pos,r,v in [(buf_pos,'t2',bufaddr),(path_pos,'a0',pathaddr),(err_pos,'t0',erraddr)]:code[pos]=I(15,r,'zero',v>>16);code[pos+1]=I(13,r,r,v&65535)
 for i,op,rs,rt,s in fix:code[i]=I(op,rt,rs,(labels[s]-(routine+4*i+4))//4)
 a.extend(struct.pack('<'+'I'*len(code),*code));a.extend(path);a.extend(bytes(bufaddr-(va+len(a)-fo)));a.extend(bytes(16*128+4));newfs=len(a)-fo;newph=(len(a)+15)&~15;a.extend(bytes(newph-len(a)));a.extend(elf[ph:ph+32]);a.extend(struct.pack('<8I',1,fo,va,0,newfs,newfs,7,16));struct.pack_into('<I',a,28,newph);need(len(a)<0x1c0000,'bank extent overlaps');a.extend(bytes(0x1c0000-len(a)));a.extend(bank)
 end=(lba*2048+len(a)+32767)&~32767
 shutil.copyfile(src,out)
 with out.open('r+b') as f:
  f.seek(lba*2048);f.write(a);f.write(bytes(end-lba*2048-len(a)));f.truncate(end);f.seek(49304+10);f.write(struct.pack('<I',len(a))+struct.pack('>I',len(a)));f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 return dict(iso_sha256=fsha(out),elf_sha256=sha(a),bank_sha256=sha(bank),rows=n,resident_segment_bytes=newfs,old_segment_bytes=fs,error_counter=hex(erraddr),buffer=hex(bufaddr),bank_file_offset=0x1c0000)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=P);p.add_argument('out',type=P);p.add_argument('--qa',type=P);args=p.parse_args();q=json.loads(args.qa.read_text()) if args.qa else None;print(json.dumps(build(args.src,args.out,q['iso_sha256'],q['elf_sha256'],q['bank_rows']) if q else build(args.src,args.out),indent=2))
