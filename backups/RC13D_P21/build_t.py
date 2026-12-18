#!/usr/bin/env python3
"""A08T: expand the A08S validated cache to all 1665 marker IDs, 16 slots.
Requires A08S build_s.py and class_cache.s (A08S_sources.zip), plus LLVM.
"""
import re, argparse, pathlib, struct, hashlib, subprocess, tempfile, sys, importlib.util
BASE='fd8416b79fad1d1c6c8673b40b0a99ab9ee1201378e00a6bda829ec5ab04bfdc'
E0='71f4d9e80b58fa1936b1ff5621e5fcb052e7e26ab46420b3ced20cb4cd88b30a'
OFF=859052032; SIZE=3745216; VA=0x8d47270; BANK=0x38d000
sha=lambda b:hashlib.sha256(b).hexdigest()
def load_s(root):
    spec=importlib.util.spec_from_file_location('build_s',root/'build_s.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s);return s
def compile_t(root):
    a=(root/'class_cache.s').read_text()
    for old,new,n in (('0x18fe70','0x18f000',2),('0x194710','0x1bc870',2),('li $t1,4','li $t1,16',1),('andi $t3,$t3,3','andi $t3,$t3,15',1),('.space 464','.space 1856',1)):
        assert a.count(old)==n;a=a.replace(old,new)
    with tempfile.TemporaryDirectory() as td:
        p=pathlib.Path(td);(p/'cache.s').write_text(a)
        for cmd in (['clang','--target=mipsel-none-elf','-march=mips2','-modd-spreg','-mno-abicalls','-fno-pic','-c',str(p/'cache.s'),'-o',str(p/'cache.o')],['ld.lld','-m','elf32ltsmip','-Ttext=0x8d47270','-e','class_lookup',str(p/'cache.o'),'-o',str(p/'cache.elf')],['llvm-objcopy','-O','binary','--only-section=.text',str(p/'cache.elf'),str(p/'cache.bin')]):subprocess.run(cmd,check=True)
        blob=(p/'cache.bin').read_bytes();symbols=subprocess.check_output(['llvm-objdump','-t',str(p/'cache.elf')],text=True)
    assert len(blob)==2120 and re.search(r'(?m)^08d47270\s+.*class_lookup$',symbols) and re.search(r'(?m)^08d472d8\s+.*class_store$',symbols)
    return blob

def build(base,root):
    assert sha(base)==BASE
    S=load_s(root);ss=list(S.spans(base));old=S.get_elf(base,ss);assert sha(old)==E0
    e=bytearray(old);po=struct.unpack_from('<I',e,28)[0];ph=[struct.unpack_from('<8I',e,po+32*i) for i in range(4)]
    assert ph[-1]==(1,0x38a880,0x8d45c00,0,6472,6472,7,16)
    fo=ph[-1][1]+VA-ph[-1][2];end=ph[-1][1]+ph[-1][4]
    assert end-fo==728 and sha(e[fo:end])=='470790c5063d80fb2c1521adf0159c2b794fa0f1d05402e6d2531296ae1195b8'
    assert not any(e[end:po]) and not any(e[po+128:BANK])
    blob=compile_t(root);headers=bytearray(e[po:po+128]);newend=fo+len(blob);newph=(newend+15)&~15;assert newph+128<BANK
    e[fo:BANK]=bytes(BANK-fo);e[fo:newend]=blob
    sz=newend-ph[-1][1];assert sz==7864;struct.pack_into('<II',headers,112,sz,sz);e[newph:newph+128]=headers;struct.pack_into('<I',e,28,newph)
    assert len(e)==SIZE and e[BANK:]==old[BANK:] and e[32:fo]==old[32:fo]
    out=bytearray(base);cover=0
    for p,k,dp,src in ss:
        lo=max(p,OFF);hi=min(p+k,OFF+SIZE)
        if lo<hi:
            assert dp is not None;out[dp+lo-p:dp+hi-p]=e[lo-OFF:hi-OFF];cover+=hi-lo
    assert cover==SIZE and list(S.spans(out))==ss and S.get_elf(out,ss)==e
    print('helper',len(blob),sha(blob),'segment',sz,'eboot',sha(e),'patch',sha(out),'phoff',hex(newph))
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('sources_s',type=pathlib.Path);a=p.parse_args()
    result=build(a.base.read_bytes(),a.sources_s)
    with a.output.open('xb') as f:f.write(result)
