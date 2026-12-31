#!/usr/bin/env python3
"""Read-only audit of A09AZ: compare native FontB palette indices and execute
the installed baseline hook's MIPS integer instructions including delay slots.
Usage: python audit_a09az_accents.py A09AZ.iso
Uses existing canonical rom_hacking/start_jp/start_jp_tool.py and
rom_hacking/a09ax_native_pmf/helpers/iso9660.py. No game bytes in output.
"""
import hashlib, json, mmap, struct, sys, pathlib, string
P=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(P.parent/'start_jp'),str(P.parent/'a09ax_native_pmf'/'helpers')]
from start_jp_tool import decode, assets
from iso9660 import iso_files
ISO_SHA='2d14661468e68f0f4097aadb73fbe6ec519b1c1c5ed182ab60576402c45834e4'
SITE=0x088a7f78; HOOK=0x08d40704; RETURN=0x088a7f80
TARGETS=dict(zip('ÁÉÍÓÚÑÜ',[0x45,0x46,0x47,0x48,0x49,0x4b,0x4d]))
CODES={0xf0|(h<<8) for h in TARGETS.values()}
def simulate(ws,code,y):
    r=[0]*32;r[16]=0x1000;pc=0;pending=None
    while 0<=pc<len(ws):
        w=ws[pc];op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;sa=w>>6&31;fn=w&63
        u=w&65535;s=u-(65536 if u&32768 else 0);target=None
        if op==35:assert (rs,s)==(16,8);r[rt]=y&0xffffffff
        elif op==37:assert (rs,s)==(16,0);r[rt]=code
        elif op==12:r[rt]=r[rs]&u
        elif op==14:r[rt]=r[rs]^u
        elif op==9:r[rt]=(r[rs]+s)&0xffffffff
        elif op==11:r[rt]=int(r[rs]<(s&0xffffffff))
        elif op==0:
            if w:assert fn==2;r[rd]=r[rt]>>sa
        elif op in (4,5):target=pc+1+s if (r[rs]==r[rt])==(op==4) else None
        elif op==2:assert (w&0x3ffffff)*4==RETURN;target=len(ws)
        else:raise ValueError(hex(w))
        r[0]=0
        if pending is not None:assert target is None;pc=pending;pending=None
        else:pc+=1;pending=target
    return r[7] if r[7]<0x80000000 else r[7]-0x100000000
def audit(path):
    with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
        digest=hashlib.sha256(m).hexdigest();assert digest==ISO_SHA
        t=iso_files(m)
        def read(name):a,n=t[name];return m[a:a+n]
        e=read('/PSP_GAME/SYSDIR/EBOOT.BIN')
        a=assets(decode(read('/PSP_GAME/USRDIR/START_JP.LZS')))
    ph=struct.unpack_from('<I',e,28)[0]
    seg=[struct.unpack_from('<8I',e,ph+32*i) for i in range(struct.unpack_from('<H',e,44)[0])]
    def code_at(va,n):
        o=next(o+va-v for typ,o,v,p,fs,ms,fl,al in seg if typ==1 and fl&1 and v<=va and va+n<=v+fs)
        return e[o:o+n]
    site,delay,ret,ret_delay=struct.unpack('<4I',code_at(SITE,16))
    assert site==0x08000000|(HOOK>>2&0x3ffffff) and delay==0x8e08000c
    assert ret==0x0e20d069 and ret_delay==0x26050010
    ws=struct.unpack('<17I',code_at(HOOK,68))
    for c in range(65536):assert simulate(ws,c,200)==200-int(c in CODES)
    for c in CODES:
        for y in (-40,0,1,272,32767):assert simulate(ws,c,y)==y-1
    assert struct.unpack('<I',code_at(0x088a9d14,4))[0]==0x0e229fb6
    def tile(i):
        g=struct.unpack_from('<H',a['fontB.fnt'],2*i)[0]
        metric=struct.unpack_from('<H',a['fontB.ftd'],2*i)[0]
        p,j=divmod(g,1296);row,col=divmod(j,36)
        tex=a[f'FontB{p:04d}.txp'];assert len(tex)==1040+512*256
        def px(y,x):
            y+=row*14;x+=col*14;bx=x//2
            n=1040+((y//8)*16+bx//16)*128+(y%8)*16+bx%16
            return (tex[n]>>(4*(x&1)))&15
        return g,metric,tuple(tuple(px(y,x) for x in range(14)) for y in range(14))
    def bounds(t):return min(i for i,r in enumerate(t) if any(r)),max(i for i,r in enumerate(t) if any(r))
    rows=[]
    for c,p in zip(TARGETS,'AEIOUNU'):
        h=TARGETS[c];g,m,u=tile(0x2360+h);pg,pm,v=tile(ord(p)-31)
        k=string.printable.index(p)+0x5c;k+=int(k>=0x7f);fg,fm,w=tile(0x2360+k)
        assert u[2:14]==v[1:13]==w[1:13] and (pg,pm,v)==(fg,fm,w)
        assert m==pm and bounds(u)==(0,13) and bounds(v)==(1,12)
        shift=simulate(ws,0xf0|(h<<8),200)-200
        rows.append(dict(character=c,plain=p,glyph=g,plain_glyph=pg,raw_body_identical_after_alignment=True,
                         raw_plain_body_y=[1,12],raw_accent_body_y=[2,13],render_origin_delta_y=shift,
                         modeled_accent_body_y_1x=[2+shift,13+shift],modeled_baseline_difference_1x=13+shift-12,
                         top_row_has_accent_pixels=any(u[0]),equal_horizontal_metric=True))
    return dict(version='A09AZ',iso_sha256=digest,hook_va=hex(HOOK),site_va=hex(SITE),actual_hook_bytes_verified=True,
                mips_codepoints_tested=65536,unchanged_other_codepoints=65529,normal_fontB_caller='0x088a9d14',
                glyphs=rows,verdict='No second -1 shift on the already corrected FontB drawing path at 1x.',
                limitations=['Static ROM audit + isolated MIPS hook simulation, not visual PPSSPP scene.',
                             'Other image-baked text, nonstandard scales, DLC-specific assets not verified.'],
                files_modified=0)
if __name__=='__main__':print(json.dumps(audit(sys.argv[1]),ensure_ascii=False,indent=2))
