#!/usr/bin/env python3
"""RC05 native on-disc renderer and 112-byte row-stride diagnostic.
Inputs: user's original ISO, PPSSPP-decrypted original ELF, exact RC04 START
and RC05 fixed-size pack. No temporary RAM patches. Not a release builder:
in-place row storage has not been certified for every engine context.
"""
import argparse, hashlib, pathlib, shutil, struct
P=pathlib.Path
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def file_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ORIGINAL_ISO='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
ORIGINAL_ELF='630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77'
HOOK_ELF='196ac67189c1a58ff03b663f7ff8c85beced8164151948716fd58c8740492c07'
STRIDE_ELF='4d82dd746d985a4d7152e2390065611e7a25e3e1fbfb8cd8a55ceb6bb62426a6'
START='1722392bb16759fc970ba82b80e3e6b4f0f318778841c6590451b27bc1894f99'
PACKS={
'e76dd0249302ea59fecbdbcb67d9ae6aaa5a9c14a736b4ffc0e80a46c77aa29d':('3dae13cbbd9450cb64aa29820a9a3839233a808b2e869e099526d16517727c98','e73ecfe923635535e9647a6d475bcc4e246245e75f3b31cf3d94f0fe2937a8de'),
'3fb32f3506cf53ad5fd90cebe152158a87e52cd687cfe35c2a4e8755efe5726d':(None,'10bf646b0a8480d8be5584bf1841442c7562edcae95290d2430bd52ebf4732b4')
}
def native(b):
    need(sha(b)==ORIGINAL_ELF,'Wrong decrypted ELF')
    site=0x088A9D1C
    old=bytes.fromhex('c801a38f21a8a302')
    hook=bytes.fromhex('c801a38ff00008240d00481600000000c508083cc85b088d0900001160232926404809002140090100000995024a09000f00282d020000110f0008242318090149a7220a21a8a302')
    need(sha(hook)=='1a4329aef856794757e78e0aeb58e734909da824a3d7e99869dc6fa18bf38a02','Hook integrity')
    need(struct.unpack_from('<I',b,28)[0]==52 and struct.unpack_from('<H',b,44)[0]==1,'ELF header')
    typ,off,va,pa,fs,ms,fl,al=struct.unpack_from('<8I',b,52)
    need((typ,off,va,pa,fs,ms,fl,al)==(1,0x54,0x08804000,0x1612e0,0x188eb0,0x53b800,7,16),'Original segment mismatch')
    so=site-va+off
    need(b[so:so+8]==old,'Original instructions differ')
    cave=(va+ms+15)&~15
    new_off=(len(b)+15)&~15
    phoff=(new_off+len(hook)+15)&~15
    def jump(pc,dst):
        need(pc%4==dst%4==0 and ((pc+4)^dst)&0xf0000000==0,'Jump region')
        return struct.pack('<I',0x08000000|((dst>>2)&0x3ffffff))
    a=bytearray(b)
    a.extend(bytes(new_off-len(a)))
    a.extend(hook[:64]+jump(cave+64,site+8)+hook[68:])
    a.extend(bytes(phoff-len(a)))
    a.extend(b[52:84])
    a.extend(struct.pack('<8I',1,new_off,cave,0,len(hook),len(hook),5,16))
    struct.pack_into('<I',a,28,phoff)
    struct.pack_into('<H',a,44,2)
    a[so:so+8]=jump(site,cave)+bytes(4)
    need(sha(a)==HOOK_ELF,'Persistent renderer hash mismatch')
    return bytes(a)
def stride112(b):
    need(sha(b)==HOOK_ELF,'Wrong renderer input')
    a=bytearray(b)
    patches=[(pc,old,old+0x40) for pc,old in [
        (0x88917c4,0x000528c0),(0x88918a4,0x000318c0),(0x88918dc,0x000528c0),
        (0x889193c,0x000318c0),(0x8891974,0x000528c0),(0x88919d4,0x000318c0),
        (0x8891a0c,0x000528c0),(0x8891a6c,0x000318c0),(0x8891aa4,0x000528c0),
        (0x8891ad8,0x000420c0),(0x8891afc,0x000420c0),(0x8891b20,0x000420c0)]]
    patches.extend([(0x8890074,0x26730038,0x26730070),
        (0x8890884,0xa2a038ac,0xa2a038e4),(0x8890888,0xa2a038e4,0xa2a03954),
        (0x88917a8,0xa24038ac,0xa24038e4),(0x88917ac,0xa24038e4,0xa2403954)])
    for pc,old,new in patches:
        off=pc-0x08804000+0x54
        need(struct.unpack_from('<I',a,off)[0]==old,'Original row instruction differs')
        struct.pack_into('<I',a,off,new)
    restored=bytearray(a)
    for pc,old,new in patches:struct.pack_into('<I',restored,pc-0x08804000+0x54,old)
    need(restored==b and sha(a)==STRIDE_ELF,'Stride hash/reversal mismatch')
    return bytes(a)
def build(iso,elf,start,pack,out):
    need(file_sha(iso)==ORIGINAL_ISO,'Wrong ISO')
    need(not out.exists(),'Output must be new')
    e=stride112(native(elf.read_bytes()))
    s=start.read_bytes();p=pack.read_bytes()
    need(sha(s)==START and len(s)==4937285,'Wrong corrected START')
    need(sha(p) in PACKS and len(p)==3362798,'Wrong fixed-size SCRIPTPACK')
    target=PACKS[sha(p)][1]
    need(len(e)==1611280 and 65536+len(e)<1703936,'EBOOT extent overlap')
    # The original ISO directory entries are fixed by the complete original hash.
    try:
        shutil.copyfile(iso,out)
        with out.open('r+b') as f:
            f.seek(65536);f.write(e)
            f.seek(49304+10);f.write(struct.pack('<I',len(e))+struct.pack('>I',len(e)))
            f.seek(508264448);f.write(p)
            f.seek(511639552);f.write(s);f.write(bytes(5012594-len(s)))
            f.seek(52910+10);f.write(struct.pack('<I',len(s))+struct.pack('>I',len(s)))
        need(file_sha(out)==target,'ISO output mismatch')
    except BaseException:
        out.unlink(missing_ok=True)
        raise
    return target
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('iso','elf','start','pack','output'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();print(build(a.iso,a.elf,a.start,a.pack,a.output))
if __name__=='__main__':main()
