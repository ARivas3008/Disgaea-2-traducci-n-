#!/usr/bin/env python3
"""RC07 compact dialogue: full event 101, fixed original member offsets.
Developer diagnostic only; not a distribution patch. Native code delta from
the tested RC05 stride112 ELF; no executable or commercial assets distributed.
"""
import argparse, hashlib, json, pathlib, shutil, struct, sys
P=pathlib.Path
HERE=P(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v94_rc05'))
import persistent_layout as p
MARKER=b'\x7f\x1d'
SOURCE_PACK='9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812'
SOURCE_ELF='4d82dd746d985a4d7152e2390065611e7a25e3e1fbfb8cd8a55ceb6bb62426a6'
TARGET_PACK='1a3a98115b19d11678a46bf6c633601977e778a27b62512f03586acbb3d4af0c'
TARGET_ELF='57a5878592aadc90ab90355d2b808cccbce08187b6b4f436a170f0df0466c599'
TARGET_ISO='1207869fe3687ac03d3337c6bd77cf8244f07c60af31b8e85991065e6319e2ca'
HOOK_EXTRA=bytes.fromhex('0000000000000000e0ffbd270000a8af0400a9af0800aaaf0c00abaf1000acaf1400adaf1800a2af1c00a1af0000b5800000a8907f0009240e000915000000000100a8901d00092449000915000000006238488646000015000000000200a5240100a424b0d264ac0000b5801a000010000000003e00a01200000000ffffa8246700092400000a911d000b240a004b110000000020004b2d3500601500000000ffff0825ffff2925f6ff2015000000002f00001000000000ffff0a917f000b242b004b1500000000feff0a9101000b2427004b15000000000000a890f00009240d000911000000008000092d2000201100000000d3080a3cf8f94a3521504801000051911a00201200000000f000152405000010000000000100b190f00015240200a424b0d264ac66384886643849862a500901030040110000000001000825663848a60000a88f0400a98f0800aa8f0c00ab8f1000ac8f1400ad8f1800a28f1c00a18f2000bd27b246220a000000000000a88f0400a98f0800aa8f0c00ab8f1000ac8f1400ad8f1800a28f1c00a18f2000bd270400a0120000000066384386fe45220a00000000e745220a000000000000000000000000000000000000000000000000000000000000000000000000bb9b9c9d9e9fa0a1a2a3a4a5a6a7a8a95c5d5e5f606162636465aaabacadaeafb08182838485868788898a8b8c8d8e8f909192939495969798999ab100b300b500666768696a6b6c6d6e6f707172737475767778797a7b7c7d7e80b700b90000')
def need(ok,msg):
    if not ok:raise ValueError(msg)
sha=p.sha
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def pinned(path,digest):
    b=path.read_bytes();need(gitsha(b)==digest,'Source blob mismatch');return json.loads(b)
def file_sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def compact_line(s,encode):
    # Stored bytes differ from runtime bytes; the pager must still use expanded width/bytes.
    b=b''.join(c.encode('ascii') if 32<=ord(c)<=126 else encode(c) for c in s)
    need(len(encode(s))+1<=101 and MARKER not in b and b'\0' not in b,'Row bounds')
    return b'\x01'+MARKER+b+b'\0'
def payload(text,advance,encode,term):
    pages=p.paginate(text,340,101,advance,encode)
    need(term in (2,3) or len(pages)==1,'Unverified new page control')
    return b'\x02'.join(b''.join(compact_line(l,encode) for l in page) for page in pages),pages
def read_talk(t):
    n,m=struct.unpack_from('<II',t);base=8+32*n
    need(n==m and base<=len(t),'TALK header')
    offs=[base+struct.unpack_from('<I',t,8+32*i)[0] for i in range(n)]+[len(t)]
    need(all(base<=a<=b<=len(t) for a,b in zip(offs,offs[1:])),'TALK offsets')
    return n,base,offs,[t[offs[i]:offs[i+1]] for i in range(n)]
def fixed_member(t,changes,aliases,capacity):
    n,base,offs,rs=read_talk(t)
    for i,r in changes.items():rs[i]=r
    head=bytearray(t[:base]);body=bytearray(t[base:offs[0]]);new_offsets=[]
    for i,r in enumerate(rs):
        if i in aliases:
            need(i>0 and rs[i-1]==r,'Alias mismatch');off=new_offsets[-1]
        else:off=len(body);body.extend(r)
        new_offsets.append(off);struct.pack_into('<I',head,8+32*i,off)
    out=bytes(head+body);need(len(out)<=capacity,'Native member capacity exceeded')
    for i,r in enumerate(rs):
        need(out[base+new_offsets[i]:base+new_offsets[i]+len(r)]==r,'Native record readback')
        need(out[8+32*i+4:8+32*i+32]==t[8+32*i+4:8+32*i+32],'Descriptor altered')
    return out
def event101(pack,fnt,ftd,start):
    need(sha(pack)==SOURCE_PACK and sha(start)=='2a28bec4aa43af44355e6f1a29c713dd85f3009893e2cae3d0f50778b22b3657','Original pack / corrected START hash')
    need(b'\x01'+MARKER not in pack and b'\x01'+MARKER not in start,'Compact marker collision')
    advance,encode=p.font_codec(fnt,ftd)
    for c in map(chr,range(32,127)):
        try:expected=encode(c)[1]
        except (ValueError,KeyError):expected=0
        need(HOOK_EXTRA[-128+ord(c)]==expected,'Native compact glyph table mismatch')
    plan=pinned(HERE.parent/'v92_p05_event101/EVENT101_PLAN.json','7f701d7b97b9bde0630e3bd44d7778bb98e424f1')
    master=pinned(HERE.parents[1]/'script/master/GAME_SCRIPT_MASTER.json','95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45')
    overlay=json.loads((HERE.parent/'v94_rc06/EDITORIAL_OVERRIDE.json').read_text())
    entry=next(r for s in master['narrative']['sections'] if s['id']=='CMP02' for r in s['entries'] if r[:4]==['101','talk01_jp.dat','920','0x29CEB'])
    turns=lambda t:[s.split('\n')[1:] for s in t.strip().split('\n\n')]
    jp,es=turns(entry[6]),turns(entry[7]);need(len(jp)==len(es)==22 and len(plan['groups'])==35,'Inventory')
    for i in range(22):
        gs=[g for g in plan['groups'] if g['turn']==i]
        need([l for g in gs for l in g['jp']]==jp[i] and ' '.join(g['es'] for g in gs)==' '.join(es[i]),'Editorial mismatch')
    c=overlay['changes'][0];need(len(overlay['changes'])==1 and c['group_offset']==85 and c['old_es']=='—Oye, ¿de verdad vas a hacerlo?' and c['new_es']=='Oye, ¿de verdad vas a hacerlo?','Override')
    o,z=struct.unpack_from('<II',pack,1500);t=pack[o:o+z];n,base,offs,rs=read_talk(t);old=rs[920]
    need(sha(old)=='9e4557f3ce1a57b0d696047b7eaddf44b06c479016471430830fe2bc0e5653b7','Native record mismatch')
    parts=[];rev=[];cursor=0;delta=0;report=[]
    for g in plan['groups']:
        s=g['offset'];orig=b''.join(b'\x01'+l.encode('cp932')+b'\0' for l in g['jp']);end=s+len(orig)
        need(s>=cursor and old[s:end]==orig and old[end]==g['terminal'],'Original native group')
        text=g['es']
        if s==85:
            need(text==c['old_es'] and g['jp']==[c['original_jp']],'Override source')
            text=c['new_es']
        b,pages=payload(text,advance,encode,g['terminal'])
        parts.extend([old[cursor:s],b]);rev.append((s+delta,orig,b));delta+=len(b)-len(orig);cursor=end
        report.append({'offset':s,'pages':pages,'native_payload_bytes':len(b),'expanded_row_bytes':[[len(encode(l))+1 for l in pg] for pg in pages]})
    parts.append(old[cursor:]);new=b''.join(parts);restored=new
    for pos,orig,b in reversed(rev):
        need(restored[pos:pos+len(b)]==b,'Reverse span');restored=restored[:pos]+orig+restored[pos+len(b):]
    need(restored==old and len(new)==3348,'Nontext or record size changed')
    nt=fixed_member(t,{920:new},[254,255,884,887],z)
    out=bytearray(pack);struct.pack_into('<I',out,1504,len(nt));out[o:o+z]=nt+bytes(z-len(nt))
    need(len(out)==len(pack) and out[:1504]==pack[:1504] and out[1508:o]==pack[1508:o] and sha(out)==TARGET_PACK,'Fixed pack mismatch')
    return bytes(out),{'groups':report,'pages':sum(len(g['pages']) for g in report),'talk_size':len(nt),'record_size':len(new),'untouched_records_verified':n-1,'release_allowed':False}
def compact_elf(elf):
    need(sha(elf)==SOURCE_ELF,'Wrong RC05 stride112 ELF')
    a=bytearray(elf);phoff=struct.unpack_from('<I',a,28)[0];typ,fo,va,pa,fs,ms,fl,al=struct.unpack_from('<8I',a,phoff+32)
    need((typ,fo,va,pa,fs,ms,fl,al)==(1,1611136,0x08d3f800,0,72,72,5,16),'Unexpected hook segment')
    a=a[:fo+fs]+HOOK_EXTRA;newfs=len(a)-fo;newph=(len(a)+15)&~15;a.extend(bytes(newph-len(a)));a.extend(elf[phoff:phoff+32]);a.extend(struct.pack('<8I',1,fo,va,0,newfs,newfs,5,16));struct.pack_into('<I',a,28,newph)
    site=0x08891790-0x08804000+0x54;need(a[site:site+8]==bytes.fromhex('0000b5801800a056'),'Original parser instructions')
    a[site:site+8]=bytes.fromhex('14fe340a00000000')
    need(sha(a)==TARGET_ELF,'Native ELF mismatch')
    return bytes(a)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('pack','fnt','ftd','start_dec','stride_elf','rc06_iso','output'):ap.add_argument(name,type=P)
    ap.add_argument('--diagnostic',action='store_true',required=True);x=ap.parse_args()
    need(not x.output.exists(),'Output must be new')
    need(file_sha(x.rc06_iso)=='d980b2b77e2a655395c7b3f7ad3d6551458628c3e820ceed28e5c275682d3de9','Wrong RC06 ISO')
    pack,qa=event101(x.pack.read_bytes(),x.fnt.read_bytes(),x.ftd.read_bytes(),x.start_dec.read_bytes());elf=compact_elf(x.stride_elf.read_bytes())
    try:
        shutil.copyfile(x.rc06_iso,x.output)
        with x.output.open('r+b') as f:
            f.seek(65536);f.write(elf);f.seek(49304+10);f.write(struct.pack('<I',len(elf))+struct.pack('>I',len(elf)));f.seek(508264448);f.write(pack)
        need(file_sha(x.output)==TARGET_ISO,'ISO output mismatch')
    except BaseException:
        x.output.unlink(missing_ok=True);raise
    print(json.dumps(qa,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
