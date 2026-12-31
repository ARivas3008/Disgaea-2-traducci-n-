#!/usr/bin/env python3
"""Export the approved FontB metrics and optionally local assets, from a verified ISO.
No game files are included in this toolkit. The --extract option reads your own ISO.
"""
import argparse, json, mmap, struct, string
from pathlib import Path
from build_font_only import readva, filehash, sha, FN, S, E, AZ_HASH
from start_jp_tool import decode, assets
from iso9660 import iso_files

FONT_ONLY_HASH='4dfa8e65e3114225e3fff6534cf3ed9703fb92e7d82a3de9eb448b2eaeb2ede2'
ACC='áéíóúÁÉÍÓÚñÑüÜäàìùāō¡¿«»º—·–'
UPPER=set('ÁÉÍÓÚÑÜ')
def get_metrics(path):
    assert filehash(path) in (FONT_ONLY_HASH,AZ_HASH),'Unexpected source ISO'
    with path.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as a:
        t=iso_files(a)
        def rd(n):p,l=t[n];return a[p:p+l]
        e=rd(E);b=assets(decode(rd(S)))
    classes=readva(e,0x08d43840,512)
    matrix=readva(e,0x08d43a40,74*32)
    widths=readva(e,0x08912350,80)
    def w(idx):return (widths[idx//2]>>(4*(idx%2)))&15
    def tile(index):
        g=struct.unpack_from('<H',b['fontB.fnt'],2*index)[0]
        m=struct.unpack_from('<H',b['fontB.ftd'],2*index)[0]
        page,cell=divmod(g,1296);row,col=divmod(cell,36)
        p=b.get(f'FontB{page:04d}.txp')
        pix=[]
        if p is not None and g:
            for y in range(14):
                for x in range(14):
                    xx=col*14+x;yy=row*14+y;bx=xx//2
                    off=1040+((yy//8)*16+bx//16)*128+(yy%8)*16+bx%16
                    if (p[off]>>(4*(xx%2)))&15:pix.append((x,y))
        return dict(glyph_id=g,ftd_u16=m,advance_px=(15-(m>>8) if m and m>>8<15 else None),
                    ink_bounds_xyxy=([min(x for x,y in pix),min(y for x,y in pix),max(x for x,y in pix),max(y for x,y in pix)] if pix else None))
    rows=[]
    for c in (chr(i) for i in range(32,127)):
        n=ord(c);trail=0x5c+string.printable.index(c);trail+=int(trail>=0x7f)
        # ASCII is the canonical representation; private aliases are included as data
        # but the installed width routine only measures F0 40..5B proportionally.
        row=dict(char=c,encoding=bytes([n]).hex(),f0_alias=bytes([0xf0,trail]).hex(),
                 measure_width_px=w(n),kerning_class=classes[n],draw_origin_y_delta_px=0,**tile(n-31))
        row['alias_font_metrics']=tile(0x2360+trail)
        rows.append(row)
    for i,c in enumerate(ACC):
        tr=0x40+i
        rows.append(dict(char=c,encoding=bytes([0xf0,tr]).hex(),measure_width_px=w(tr+64),
                         kerning_class=classes[256+tr],draw_origin_y_delta_px=-int(c in UPPER),**tile(0x2360+tr)))
    used=sorted({r['kerning_class'] for r in rows})
    def k(a,b):return (matrix[a*32+b//4]>>(2*(b%4)))&3
    assert max(classes)<74
    info=dict(version='A09AZ',atlas=dict(cell_px=[14,14],page_px=[512,512],cells_per_row=36,cells_per_page=1296,bpp=4,header_palette_bytes=1040,swizzle='PSP 16-byte x 8-row blocks, low nibble first'),
        source='verified FontB',metric_rule='15 - (FTD >> 8) when FTD != 0 and high byte < 15; otherwise native advance',
        spacing=dict(draw_space_multiplier=0.20000000298023224,measure_space_px=w(32),kern_adjustment='subtract 0..3 px from advance; native renderer guards FontB FTD[1]==0x0C00 and next glyph eligibility'),
        fullwidth_map={'8260-8279':'A-Z','8281-829A':'a-z'},rows=rows,
        kerning=dict(class_map_512=list(classes),matrix_74x32_packed=list(matrix),used_classes=used,
                     adjustment_formula='(matrix[prev_class*32 + next_class//4] >> (2*(next_class%4))) & 3'),
        hashes={n:sha(b[n]) for n in FN})
    return info,{n:b[n] for n in FN}
def measure_latin(text,info):
    """Portable measurement model for the ordinary ASCII and supported F0 path.
    Not a full reimplementation of the game's markup, numeric special cases or Japanese renderer.
    """
    if "~" in text:raise ValueError("Legacy markup path not covered by this model")
    rows={r['char']:r for r in info['rows']};matrix=info['kerning']['matrix_74x32_packed']
    prev=total=0
    for c in text:
        r=rows[c];n=r['kerning_class']
        total+=r['measure_width_px']-((matrix[prev*32+n//4]>>(2*(n%4)))&3);prev=n
    return total

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('iso',type=Path);ap.add_argument('json',type=Path)
    ap.add_argument('--extract',type=Path,help='extract the four local font resources to this new directory')
    args=ap.parse_args()
    info,b=get_metrics(args.iso)
    args.json.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    if args.extract:
        args.extract.mkdir(exist_ok=False,parents=True)
        for n,d in b.items():(args.extract/n).write_bytes(d)
