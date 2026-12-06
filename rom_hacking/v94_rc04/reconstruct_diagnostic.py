#!/usr/bin/env python3
"""RC04 reconstructed font and complete event 101 static diagnostic.
No commercial assets distributed. Developer outputs only, not a release.
"""
import argparse, hashlib, json, pathlib, string, struct, sys
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT/"tools/font/v91_p02"),str(HERE.parent/"v94_rc03"),str(HERE.parent/"v92_p03")]
import generar_fuente as gf
import bearing_variant as bv
from probe_doublebyte import index,member_ranges
from layout_bounded import layout
import paginate_native as pn

def need(ok,msg):
    if not ok:raise ValueError(msg)
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(b,i):return struct.unpack_from("<H",b,2*i)[0]
def put(b,i,v):struct.pack_into("<H",b,2*i,v)
FONT_TARGET={
"fontB.fnt":"6e369bd16085fc03caae0a2c0f9a4d25295ca7acfb2e202206d1e8543abd6a89",
"fontB.ftd":"93c34ea362c9db7b3be4651d814c08cf054ad92e3666a9d3c7eb60687fafa3a5",
"FontB0000.txp":"ac47b974c353b9125d14051fe02f57f0a4ed5aa36e1cf2de310349bd05fea150",
"FontB0001.txp":"008b14473c40021e223d9b3d85f899b0e9e379ba69c1c4e954606cb0647a8019"}
PACK_TARGET={27:"63f86d195b59fdfef72b60f39a68690097377f5ffd6596fdf79a92856e6a98e2",
40:"b4e1566966f1f6e6df2624a30d6a84638e993f9bf87bbc5681c32ccb42e410f5"}
def font(start):
    recipe=json.loads((ROOT/"tools/font/v91_p02/font_recipe.json").read_text())
    dec=gf.lzs(start)
    dec,_=gf.patchfont(dec,recipe)
    ranges=member_ranges(dec)
    resources={n:dec[slice(*ranges[n])] for n in bv.BASE}
    fnt=bytearray(resources["fontB.fnt"]);ftd=bytearray(resources["fontB.ftd"]);codes={}
    for i,c in enumerate(string.printable[:95]):
        if not 32<=ord(c)<=126:continue
        trail=0x5c+i+(0x5c+i>=0x7f);idx=0x2360+trail
        j=index(c.encode());g=read(fnt,j);m=read(ftd,j)
        if c==" ":g=read(fnt,index(bytes.fromhex("8140")));m=0x0a00
        if g:
            need(read(fnt,idx)==0,"Occupied alias");put(fnt,idx,g);put(ftd,idx,m);codes[c]=idx
    codes.update({c:0x23a0+i for i,c in enumerate("áéíóúÁÉÍÓÚñÑüÜäàìùāō")})
    codes.update({c:0x23b4+i for i,c in enumerate("¡¿«»º—·–")})
    resources.update({"fontB.fnt":bytes(fnt),"fontB.ftd":bytes(ftd)})
    resources.update(bv.apply(resources))
    fnt=bytearray(resources["fontB.fnt"]);ftd=bytearray(resources["fontB.ftd"])
    a=[bv.atlas(resources["FontB0000.txp"]),bv.atlas(resources["FontB0001.txp"])]
    def cell(g):return bv.cell(a[g//1296],g)
    used={read(fnt,i) for i in range(len(fnt)//2)}
    for k,(c,dx,dy,rot) in enumerate([(c,2,0,False) for c in "íÍì¡!"]+[(c,1,0,False) for c in "jr"]+[("¿",0,0,True),("v",0,1,False),("z",0,1,False)]):
        idx=codes[c];old=read(fnt,idx);m=read(ftd,idx);new=2535+k
        dst=cell(new);src=cell(old).copy()
        need(new not in used and not dst.any(),"Occupied new glyph")
        if rot:
            q=cell(read(fnt,codes["?"]));ys,xs=np.where(q);ink=q[ys.min():ys.max()+1,xs.min():xs.max()+1]
            dst[2:2+ink.shape[0],:ink.shape[1]]=ink[::-1,::-1];metric=read(ftd,codes["?"])
        else:
            need(not src[:,:dx].any() and not src[:dy,:].any(),"Clipped ink")
            dst[:14-dy,:14-dx]=src[dy:,dx:]
            need(np.count_nonzero(src)==np.count_nonzero(dst),"Lost pixels")
            need((m&255)>=dx and (m>>8)+dx<15,"Invalid metric")
            metric=(((m>>8)+dx)<<8)|((m&255)-dx)
        put(fnt,idx,new);put(ftd,idx,metric)
    plane=a[1][:,::2]|(a[1][:,1::2]<<4)
    resources.update({"fontB.fnt":bytes(fnt),"fontB.ftd":bytes(ftd),"FontB0001.txp":resources["FontB0001.txp"][:1040]+plane.reshape(64,8,16,16).transpose(0,2,1,3).tobytes()})
    need(all(sha(resources[n])==h for n,h in FONT_TARGET.items()),"Corrected font hash mismatch")
    advances={c:15-(read(ftd,i)>>8) for c,i in codes.items() if read(fnt,i) and read(ftd,i)>>8<15}
    codec=lambda s:b"".join(bytes((0xf0,codes[c]-0x2360)) for c in s)
    return resources,advances,codec

def event(pack,adv,encode,cap):
    need(sha(pack)=="9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812","Original pack mismatch")
    raw=(HERE.parent/"v92_p05_event101/EVENT101_PLAN.json").read_bytes()
    need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\\0"+raw).hexdigest()=="7f701d7b97b9bde0630e3bd44d7778bb98e424f1","Plan mismatch")
    plan=json.loads(raw);need(plan["master_blob"]=="95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45","Master mismatch")
    # Historical plan is pinned; original JP text is checked against native bytes.
    talk=pn.unpack_pack(pack)[plan["resource"]];hdr,off,old=pn.talk_record(talk,920)
    need(hdr[1]==101 and off==0x29ceb and sha(old)=="9e4557f3ce1a57b0d696047b7eaddf44b06c479016471430830fe2bc0e5653b7","Record mismatch")
    pieces=[];reverse=[];cursor=delta=pages=lines=maxwidth=0
    for g in plan["groups"]:
        start=g["offset"];orig=pn.jp_page(g["jp"]);end=start+len(orig)
        need(start>=cursor and old[start:end]==orig and old[end]==g["terminal"],"Native group mismatch")
        pg=layout(g["es"],272,3,adv.__getitem__,encode,cap*2+1)
        need(" ".join(s for p in pg for s in p)==g["es"],"Editorial loss")
        need(g["terminal"] in (2,3) or len(pg)==1,"Unverified continuation control")
        b=b"\\x02".join(b"".join(b"\\x01"+encode(s)+b"\\0" for s in p) for p in pg)
        pieces.extend([old[cursor:start],b]);reverse.append((start+delta,orig,b));delta+=len(b)-len(orig);cursor=end
        pages+=len(pg);lines+=sum(map(len,pg));maxwidth=max(maxwidth,max(sum(adv[c] for c in s) for p in pg for s in p))
    pieces.append(old[cursor:]);new=b"".join(pieces);restored=bytearray(new)
    for pos,orig,b in reversed(reverse):
        need(restored[pos:pos+len(b)]==b,"Reverse delta");restored[pos:pos+len(b)]=orig
    need(restored==old,"Nontext changed")
    nt,n=pn.rebuild_talk(talk,920,new);out=pn.rebuild_pack(pack,plan["resource"],nt)
    need(n==970 and sha(out)==PACK_TARGET[cap],"Static pack result mismatch")
    need(len(out)<=511639552-508264448,"Exceeds observed physical ISO gap")
    return out,dict(groups=len(plan["groups"]),pages=pages,lines=lines,max_width=maxwidth,record_bytes=len(new),pack_bytes=len(out),growth=len(out)-len(pack),pack_sha256=sha(out),unchanged_talk_records=n-1,runtime_certified=False)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("start_lzs","scriptpack","output"):p.add_argument(name,type=pathlib.Path)
    p.add_argument("--cap",type=int,choices=(27,40),default=27)
    args=p.parse_args()
    need(not args.output.exists(),"Output must be new")
    resources,adv,encode=font(args.start_lzs.read_bytes())
    pack,qa=event(args.scriptpack.read_bytes(),adv,encode,args.cap)
    args.output.mkdir()
    for n,b in resources.items():(args.output/n).write_bytes(b)
    (args.output/"SCRIPTPACK.DAT").write_bytes(pack)
    (args.output/"QA.json").write_text(json.dumps(qa,indent=2))
if __name__=="__main__":main()
