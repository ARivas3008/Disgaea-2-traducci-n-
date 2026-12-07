#!/usr/bin/env python3
"""RC10I: reproducible pair of isolated coexistence fixtures. Not a full RC08 rebuild.
Use original game inputs locally; never distribute the generated ISO/ELF/resources.
"""
import argparse, hashlib, json, pathlib, shutil, struct, subprocess, sys, tempfile
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path[:0]=[str(RH/x) for x in ('v94_rc08','v94_canonical','v94_rc07','v94_rc05','v94_rc04')]
import bank_engine as be
import disk_bank as db
import compact_event101 as compact
import build_native_stride112 as native
import reconstruct_diagnostic as font
import persistent_layout as layout
from extend_narrative import font_extra
from fixture_overlay import overlay_fixture
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,o,n):
    with p.open('rb') as f:f.seek(o);return f.read(n)
def iso_out(src,out,elf,pack=None,start=None):
    need(not out.exists(),'output exists')
    pos=src.stat().st_size;v=(pos+len(elf)+2047)//2048
    with src.open('rb') as f,out.open('xb') as g:shutil.copyfileobj(f,g,4<<20)
    try:
        with out.open('r+b') as f:
            f.seek(pos);f.write(elf);f.write(bytes(v*2048-pos-len(elf)))
            fields=[(49306,pos//2048),(49314,len(elf)),(16*2048+80,v)]
            if pack is not None:
                need(len(pack)==3362798,'pack bounds');f.seek(508264448);f.write(pack)
            if start is not None:
                need(len(start)<=5012594,'START bounds');f.seek(511639552);f.write(start);f.write(bytes(5012594-len(start)));fields.append((52920,len(start)))
            for o,x in fields:f.seek(o);f.write(struct.pack('<I',x)+struct.pack('>I',x))
    except BaseException:
        out.unlink(missing_ok=True);raise
def build(src,elf,out):
    need(__debug__,'do not use python -O')
    need(fsha(src)==native.ORIGINAL_ISO and fsha(elf)==native.ORIGINAL_ELF,'original pins')
    need(not out.exists(),'use a new output directory');out.mkdir()
    pack=read(src,508264448,3362798);s=read(src,511639552,5012594);raw=font.gf.lzs(s)
    ix=font.member_ranges(raw);res,_,_=font.font(s)
    res,adv,enc=font_extra(res)
    # Two approved lines of the pinned event plan; RC06 correction only on first.
    plan=(RH/'v92_p05_event101/EVENT101_PLAN.json').read_bytes()
    need(hashlib.sha1(b'blob '+str(len(plan)).encode()+b'\0'+plan).hexdigest()=='7f701d7b97b9bde0630e3bd44d7778bb98e424f1','plan')
    g=json.loads(plan)['groups']
    override=json.loads((RH/'v94_rc06/EDITORIAL_OVERRIDE.json').read_text())['changes'][0]
    need(g[0]['es']==override['old_es'] and override['group_offset']==85,'RC06')
    text0=override['new_es'];text1=g[1]['es']
    need(text0=='Oye, ¿de verdad vas a hacerlo?' and text1=='No hace falta todo esto. Con que yo encuentre al rey demonio Zenon, basta.','fixture text')
    bank=be.Bank(adv,enc)
    need(layout.paginate(text0,340,101,adv,enc)==[[text0]],'first row')
    token=bank.token(text0);need(token==b'\x01\x7f\x1a   \0','legacy token')
    h=1468;o,z=struct.unpack_from('<II',pack,h+32);t=pack[o:o+z]
    n,base,offs,rs=compact.read_talk(t);old=rs[920]
    need(sha(old)=='9e4557f3ce1a57b0d696047b7eaddf44b06c479016471430830fe2bc0e5653b7','ritual record')
    body=old[:85]+token+old[117:];need(sha(body)=='d3b8a533ef72c5effbcbe6b0bdf8f8f49462715607e4b86837de3d7db5da18c1','post-legacy identity')
    nt=compact.fixed_member(t,{920:body},[],len(t));need(len(nt)==len(t)-25,'record extent')
    newpack=bytearray(pack);struct.pack_into('<I',newpack,h+36,len(nt));newpack[o:o+z]=nt.ljust(z,b'\0')
    renderer=native.stride112(native.native(elf.read_bytes()));resident,_=bank.elf(renderer)
    need(sha(resident)=='56a6aac87739e459e3ee07c102134f9a4bbc9ef6224742c2fd5560c0ff88f621','resident fixture')
    pages=layout.paginate(text1,340,101,adv,enc);need(len(pages)==1 and len(pages[0])==2,'second group')
    ov=b''.join(b'\x01'+enc(l)+b'\0' for l in pages[0])
    need(len(ov)==150 and body[115]==1 and body[187]==3,'second span')
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        td=P(tmp);stage=td/'resident.iso';disk=td/'disk.iso'
        iso_out(src,stage,resident)
        q=db.build(stage,disk,fsha(stage),sha(resident),1)
        need(q['elf_sha256']=='80725c93f3fa659d73843d3b27d3fbfa7bb7b6ff1d8d4861bea48be00950b129','legacy disk fixture')
        l=struct.unpack('<I',read(disk,49306,4))[0];size=struct.unpack('<I',read(disk,49314,4))[0];legacy=read(disk,l*2048,size)
        combined,labels,seg=overlay_fixture(legacy,body,115,187,ov)
        need(sha(combined)=='9843475fc0c7f589c827ba248b7d5d7f7275e97dffaedecdd2d256e26d79357a','combined fixture')
        exe=td/'compress'
        subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
        results=[]
        for pad,name,sh,ih in [(13,'misaligned','ce858ace8880a5433797517bb623cdc1e5597c3d365b6a533e8abf57bce13c5b','2ddb7b003425a0ec385101453f7f55ade8af0b6764afda489808132625c37302'),(16,'aligned','31f6540aae8b2a9f4352b0dc4e26c1cf9bb5c5641bdf2f2f46285845450cadbe','7ddc30e1effcee692e2a10c1b36b9bb4d0b90a8a0018f6606998744c892ba1ae')]:
            changes={**res,'talk00.dat':raw[slice(*ix['talk00.dat'])]+bytes(pad)}
            head=bytearray(raw[:min(v[0] for v in ix.values())]);data=bytearray()
            for i,(n,(a,b)) in enumerate(ix.items()):
                data.extend(changes.get(n,raw[a:b]));struct.pack_into('<I',head,16+32*i,len(data))
            decoded=bytes(head)+data
            newix=font.member_ranges(decoded)
            need(all(newix[n][0]%16==pad%16 for n in res),'font offsets')
            marker=struct.unpack_from('<I',s,12)[0];tokens=subprocess.run([str(exe),str(marker)],input=decoded,stdout=subprocess.PIPE,check=True).stdout
            start=b'dat\0'+struct.pack('<III',len(decoded),len(tokens)+12,marker)+tokens
            need(sha(start)==sh and font.gf.lzs(start)==decoded,'START hash')
            dest=out/(name+'.iso');iso_out(src,dest,combined,newpack,start)
            need(fsha(dest)==ih,'ISO hash')
            results.append(dict(name=name,iso_sha256=ih,start_sha256=sh,padding=pad))
    return dict(fixtures=results,legacy=q,combined_elf_sha256=sha(combined),labels=labels,overlay_resident_bytes=seg,release_allowed=False)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('iso','elf','out'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();print(json.dumps(build(a.iso,a.elf,a.out),indent=2))
