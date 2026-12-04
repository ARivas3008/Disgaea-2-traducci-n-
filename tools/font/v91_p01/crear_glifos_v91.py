#!/usr/bin/env python3
"""Disgaea 2 ULJS00183 — native FontB glyph patch, prototype V91-P01.
Requires Python 3, numpy and Pillow. Does not distribute original font files.
Reads the original ISO or a ZIP with an intact prefix reaching START_JP.LZS.
Outputs a locally patched decompressed START_JP, manifest, and preview.
No ISO or executable modification; F0xx mapping requires runtime certification.
"""
import argparse, hashlib, json, struct, zlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SOURCE_SHA='16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18'
SOURCE_OFF=511639552
SOURCE_SIZE=5012594
def sha(b): return hashlib.sha256(b).hexdigest()
def read_start(path):
    with open(path,'rb') as f:
        h=f.read(30)
        if h[:4]!=b'PK\x03\x04':
            f.seek(SOURCE_OFF); b=f.read(SOURCE_SIZE)
        else:
            _,_,flags,method,_,_,_,_,_,nl,xl=struct.unpack('<4s5H3I2H',h)
            assert method==8 and not flags&1
            f.seek(30+nl+xl); z=zlib.decompressobj(-15); pos=0; out=bytearray()
            while pos<SOURCE_OFF+SOURCE_SIZE:
                c=f.read(1024*1024)
                if not c: break
                d=z.decompress(c); lo=max(pos,SOURCE_OFF); hi=min(pos+len(d),SOURCE_OFF+SOURCE_SIZE)
                if lo<hi: out.extend(d[lo-pos:hi-pos])
                pos+=len(d)
            b=bytes(out)
    if sha(b)!=SOURCE_SHA: raise ValueError('Unexpected START_JP.LZS SHA-256; source not certified')
    return b
def lzs(b):
    size=struct.unpack_from('<I',b,4)[0]; marker=b[12]; out=bytearray();i=16
    while i<len(b):
        c=b[i];i+=1
        if c!=marker:out.append(c);continue
        x=b[i];i+=1
        if x==marker:out.append(marker);continue
        if x>marker:x-=1
        n=b[i];i+=1
        assert 0<x<=len(out)
        out.extend((out[-x:]*((n+x-1)//x))[:n])
    assert len(out)==size
    return out
def records(b):
    n=struct.unpack_from('<I',b)[0];base=16+32*n;prev=0;out={}
    for i in range(n):
        o=16+32*i;end=struct.unpack_from('<I',b,o)[0]
        name=b[o+4:o+32].split(b'\0')[0].decode('ascii')
        assert prev<=end<=len(b)-base
        out[name]=(base+prev,base+end);prev=end
    assert base+prev==len(b)
    return out
def index(c):
    b=c.encode('cp932')
    if len(b)==1:return b[0]-31
    lead,trail=b
    return 96+((lead-0x81) if lead<0xe0 else (lead-0xe0+31))*192+trail-0x40
def decode(b):
    arr=np.frombuffer(b[1040:],np.uint8).reshape(64,16,8,16).transpose(0,2,1,3).reshape(512,256)
    p=np.empty((512,512),np.uint8);p[:,::2]=arr&15;p[:,1::2]=arr>>4
    return p
def encode(p):
    arr=p[:,::2]|(p[:,1::2]<<4)
    return arr.reshape(64,8,16,16).transpose(0,2,1,3).tobytes()
def tile(pages,g):
    p,i=divmod(int(g),1296); y,x=divmod(i,36)
    return pages[p][14*y:14*y+14,14*x:14*x+14]
def crop(a):
    y,x=np.nonzero(a);return a[y.min():y.max()+1,x.min():x.max()+1]
def resize(a,w,h):
    return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.NEAREST)).copy()
def place(a,b,x,y):
    h,w=b.shape;assert x>=0 and y>=0 and x+w<=14 and y+h<=14
    a[y:y+h,x:x+w]=np.maximum(a[y:y+h,x:x+w],b)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('source',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    raw=lzs(read_start(args.source)); r=records(raw)
    original=bytes(raw); names=['FontB0000.txp','FontB0001.txp']
    orig=[bytes(raw[s:e]) for s,e in [r[n] for n in names]]
    pages=[decode(t) for t in orig]; before=[p.copy() for p in pages]
    for t,p in zip(orig,pages):assert encode(p)==t[1040:]
    s,e=r['fontB.fnt']; fnt=np.frombuffer(raw[s:e],dtype='<u2').copy()
    s,e=r['fontB.ftd']; ftd=np.frombuffer(raw[s:e],dtype='<u2').copy()
    ofnt=fnt.copy();oftd=ftd.copy()
    def get(c):return tile(before,ofnt[index(c)]).copy()
    # Derive diacritic samples directly from original slash, i dot, and wave.
    acute=get('/')[4:7,3:6].copy()
    grave=acute[:,::-1].copy()
    dot=get('i')[1:3,2:4].copy()
    tilde=resize(crop(get('～')),6,3)
    macron=resize(crop(get('－')),5,2)
    accents={'acute':acute,'grave':grave,'tilde':tilde,'macron':macron}
    dia=np.zeros((2,5),np.uint8)
    dia[:,0:2]=dot;dia[:,3:5]=dot;accents['dia']=dia
    glyphs={}
    def accented(c,base,kind):
        g=get(base); mark=accents[kind]
        if base=='i':g[:4]=0
        if base.isupper():
            # Fit the original silhouette into nine rows; retain baseline and width.
            body=g[1:13].copy();g[:]=0;g[4:13]=resize(body,14,9)
        ys,xs=np.nonzero(g);center=(xs.min()+xs.max())/2
        x=max(0,min(14-mark.shape[1],int(round(center-(mark.shape[1]-1)/2))))
        place(g,mark,x,0 if mark.shape[0]==3 else 1)
        glyphs[c]=(g,base,int(oftd[index(base)]),kind)
    for c,b in zip('áéíóúÁÉÍÓÚ','aeiouAEIOU'):accented(c,b,'acute')
    for c,b in [('ñ','n'),('Ñ','N')]:accented(c,b,'tilde')
    for c,b in [('ü','u'),('Ü','U'),('ä','a')]:accented(c,b,'dia')
    for c,b in [('à','a'),('ì','i'),('ù','u')]:accented(c,b,'grave')
    for c,b in [('ā','a'),('ō','o')]:accented(c,b,'macron')
    def add(c,g,b,metric,method):glyphs[c]=(g,b,metric,method)
    # The original narrow ASCII question mark is absent. Use native full-width form.
    qmark=np.zeros((14,14),np.uint8);place(qmark,resize(crop(get('？')),7,12),0,1)
    add('?',qmark,'？',0x700,'narrow native question')
    for c,b,g,m in [('¡','!',get('!'),int(oftd[index('!')])),('¿','？',qmark,0x700)]:
        a=np.zeros((14,14),np.uint8);a[1:14]=g[1:14][::-1];add(c,a,b,m,'vertical flip')
    for c,b in [('«','＜'),('»','＞')]:
        a=np.zeros((14,14),np.uint8);chev=resize(crop(get(b)),4,7)
        place(a,chev,0,4);place(a,chev,4,4);add(c,a,b,0x600,'two native chevrons')
    a=np.zeros((14,14),np.uint8);place(a,resize(crop(get('o')),5,6),1,1);add('º',a,'o',0x700,'native o superscript')
    a=np.zeros((14,14),np.uint8);place(a,resize(crop(get('－')),10,2),1,6);add('—',a,'－',int(oftd[index('－')]),'native long dash')
    a=np.zeros((14,14),np.uint8);place(a,crop(get('.')),2,6);add('·',a,'.',0x902,'native dot raised')
    # Missing ASCII letters: source glyphs from native full-width alphabet.
    for c,b in [('q','ｑ'),('v','ｖ'),('z','ｚ')]:
        a=np.zeros((14,14),np.uint8);g=crop(get(b))
        place(a,resize(g,7,min(g.shape[0],10)),0,4);add(c,a,b,0x700,'narrow native fullwidth')
    rows=[]; private=0
    for i,(c,(g,b,m,method)) in enumerate(glyphs.items()):
        gid=2490+i
        assert not tile(before,gid).any()
        if ord(c)<128: encoded=c.encode('cp932'); ix=index(c)
        else:
            surrogate=chr(0xe000+private);private+=1;encoded=surrogate.encode('cp932');ix=index(surrogate)
        assert ofnt[ix]==0 and oftd[ix]==0
        tile(pages,gid)[:]=g;fnt[ix]=gid;ftd[ix]=m
        rows.append(dict(character=c,source=b,method=method,cp932_hex=encoded.hex().upper(),glyph=gid,table_index=ix,metric=f'{m:04X}',pixels=int(np.count_nonzero(g))))
    for name,old,page in zip(names,orig,pages):
        s,e=r[name];raw[s:e]=old[:1040]+encode(page)
        assert bytes(raw[s:s+1040])==old[:1040]
    for n,table in [('fontB.fnt',fnt),('fontB.ftd',ftd)]:
        s,e=r[n];raw[s:e]=table.tobytes()
    assert len(raw)==len(original)
    for g in range(2490): assert np.array_equal(tile(pages,g),tile(before,g))
    changed=set(range(2490,2490+len(rows)))
    for g in range(2490,2592):
        if g not in changed:assert np.array_equal(tile(pages,g),tile(before,g))
    for n,(s,e) in r.items():
        if n not in names+['fontB.fnt','fontB.ftd']:assert raw[s:e]==original[s:e]
    assert np.count_nonzero(ofnt!=fnt)==len(rows)==np.count_nonzero(oftd!=ftd)
    for row in rows:
        assert fnt[row['table_index']]==row['glyph']
        assert tile(pages,row['glyph']).any()
    # Local native output only; do not distribute proprietary full font files.
    (args.output/'START_JP_V91_P01.dec').write_bytes(raw)
    (args.output/'glyph_manifest.json').write_text(json.dumps({'source_sha256':SOURCE_SHA,'decoded_original_sha256':sha(original),'decoded_patched_sha256':sha(raw),'runtime_certified':False,'rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
    # Comparison on neutral background, nearest neighbour. Actual alpha indices, no simulated game screenshot.
    cols=8; scale=5; cellw=108;cellh=115
    im=Image.new('RGB',(cols*cellw,((len(rows)+cols-1)//cols)*cellh+35),(27,32,42))
    draw=ImageDraw.Draw(im)
    try: label_font=ImageFont.truetype('DejaVuSans.ttf',13)
    except OSError: label_font=ImageFont.load_default()
    draw.text((10,8),'V91-P01 | Native FontB | 14 x 14 px | nearest-neighbor 5x',fill='white')
    for i,row in enumerate(rows):
        x=i%cols*cellw;y=i//cols*cellh+35
        tileim=Image.fromarray(tile(pages,row['glyph'])*17).resize((14*scale,14*scale),Image.Resampling.NEAREST)
        im.paste((255,255,255),(x+19,y+7,x+89,y+77),tileim)
        draw.rectangle((x+18,y+6,x+89,y+77),outline=(73,83,102))
        draw.text((x+8,y+81),f"{row['character']}  {row['cp932_hex']}",fill='white',font=label_font)
        draw.text((x+8,y+96),f"glyph {row['glyph']}",fill=(175,188,210))
    im.save(args.output/'preview.png')
    print(f'{len(rows)} glyphs; {private} private CP932 codes; original 2490 tiles unchanged; manifest and local native output written.')
if __name__=='__main__':main()
