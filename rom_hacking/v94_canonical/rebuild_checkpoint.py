#!/usr/bin/env python3
"""Rebuild exact RC07 diagnostic from user's Japanese ISO and decrypted original EBOOT.
Source-only canonical recovery checkpoint, NOT a complete Spanish distribution.
Requires Python 3.11+, numpy, C++17 compiler, and PPSSPP's original decrypted EBOOT dump.
"""
import argparse, hashlib, json, pathlib, shutil, struct, subprocess, sys, tempfile
P=pathlib.Path; HERE=P(__file__).resolve().parent; RH=HERE.parent
sys.path[:0]=[str(RH/x) for x in ('v94_rc07','v94_rc06','v94_rc05','v94_rc04')]
import reconstruct_diagnostic as font
import compact_event101 as compact
import merge_npc_fixed as npc
import build_native_stride112 as native

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build(iso,original_elf,out,cxx='g++'):
    need(not out.exists() and iso.resolve()!=out.resolve(),'Output must be new')
    need(file_sha(iso)==native.ORIGINAL_ISO,'Wrong original Japanese ISO')
    original_elf=original_elf.read_bytes();need(sha(original_elf)==native.ORIGINAL_ELF,'Wrong decrypted original EBOOT')
    with iso.open('rb') as f:
        f.seek(508264448);pack=f.read(3362798);f.seek(511639552);start=f.read(5012594)
    need(sha(pack)==compact.SOURCE_PACK and sha(start)=='16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18','Original resource mismatch')
    res,_,_=font.font(start);raw=font.gf.lzs(start);ix=font.member_ranges(raw);a=bytearray(raw)
    for n,b in res.items():
        lo,hi=ix[n];need(hi-lo==len(b),'Font resource length');a[lo:hi]=b
    a=bytes(a);need(sha(a)=='2a28bec4aa43af44355e6f1a29c713dd85f3009893e2cae3d0f50778b22b3657','Corrected START mismatch')
    with tempfile.TemporaryDirectory() as tmp:
        exe=P(tmp)/'compress';subprocess.run([cxx,'-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
        marker=struct.unpack_from('<I',start,12)[0];tokens=subprocess.run([str(exe),str(marker)],input=a,stdout=subprocess.PIPE,check=True).stdout
    cs=b'dat\0'+struct.pack('<III',len(a),len(tokens)+12,marker)+tokens
    need(sha(cs)==native.START and font.gf.lzs(cs)==a,'Recompression mismatch')
    fnt,ftd=res['fontB.fnt'],res['fontB.ftd'];rp,qr=compact.event101(pack,fnt,ftd,a);cp,qn=npc.build(pack,rp,fnt,ftd)
    elf=compact.compact_elf(native.stride112(native.native(original_elf)))
    need(sha(elf)==compact.TARGET_ELF and sha(cp)==npc.TARGET_PACK,'Native checkpoint mismatch')
    try:
        with iso.open('rb') as src,out.open('xb') as dst:shutil.copyfileobj(src,dst,4*1024*1024)
        with out.open('r+b') as f:
            f.seek(65536);f.write(elf);f.seek(49304+10);f.write(struct.pack('<I',len(elf))+struct.pack('>I',len(elf)))
            f.seek(508264448);f.write(cp);f.seek(511639552);f.write(cs);f.write(bytes(5012594-len(cs)))
            f.seek(52910+10);f.write(struct.pack('<I',len(cs))+struct.pack('>I',len(cs)))
        need(file_sha(out)==npc.TARGET_ISO,'Canonical checkpoint ISO hash mismatch')
    except BaseException:
        out.unlink(missing_ok=True);raise
    return {'iso_sha256':npc.TARGET_ISO,'pack_sha256':sha(cp),'elf_sha256':sha(elf),'start_sha256':sha(cs),'narrative_blocks_static':21,'ritual_groups':len(qr['groups']),'npc_keys':qn['accepted'],'npc_physical_records':qn['physical_npc_records'],'release_allowed':False}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('iso','decrypted_eboot','output'):ap.add_argument(name,type=P)
    ap.add_argument('--cxx',default='g++');ap.add_argument('--diagnostic',action='store_true',required=True);a=ap.parse_args()
    print(json.dumps(build(a.iso,a.decrypted_eboot,a.output,a.cxx),indent=2))
if __name__=='__main__':main()
