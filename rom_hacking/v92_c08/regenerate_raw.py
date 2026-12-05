#!/usr/bin/env python3
"""Regenerate C08 raw record changes from the published plan.
Independent reproduction path; exact LZS forward/reverse spans are in the chat ZIP.
Use originals only. No runtime certification.
"""
import argparse, collections, hashlib, json, re, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"v92_p05"))
import batch_npc as b
pn,st=b.pn,b.st
VIS=set("￥㍉⑫□△○×")
MARK=set("＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×")
def req(x,m):
    if not x:raise ValueError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def fnv(s):
    h=2166136261
    for c in s:h=((h^ord(c))*16777619)&0xffffffff
    return f"{h:08x}"
def seq(s):return "".join(c for c in s if c in MARK)
def key(e):return (e["resource"],int(e["record"]),int(e["event"]),int(e["offset"],16))
def read(p,blob):
    d=p.read_bytes();req(hashlib.sha1(b"blob "+str(len(d)).encode()+b"\0"+d).hexdigest()==blob,"pinned input")
    return json.loads(d)
def lines(body):
    a=[]
    for m in re.finditer(rb"\x01([^\x00\x01-\x1f]+)\x00",body):
        try:s=m[1].decode("cp932")
        except UnicodeDecodeError:continue
        a.append((m.start(),m.end(),s))
    return a
class Codec:
    def __init__(self,assets,rows):
        self.fnt=assets["fontB.fnt"];self.ftd=assets["fontB.ftd"]
        self.c={r["character"]:(bytes.fromhex(r["cp932_hex"]),int(r["metric"],16)) for r in rows}
        req(len(self.c)==42,"FontB V91-P02")
        self.c["−"]=(bytes.fromhex("817c"),None)
        self.inv={v[0]:k for k,v in self.c.items()}
        req(len(self.inv)==len(self.c),"codec ambiguity")
    def char(self,c):return self.c[c][0] if c in self.c else c.encode("cp932")
    def encode(self,s):
        q=[]
        for c in s:
            d=self.char(c);req(self.inv.get(d,d.decode("cp932"))==c,"encoding loss");q.append(d)
        return b"".join(q)
    def width(self,c):
        d=self.char(c)
        if len(d)==1:i=d[0]-31
        else:
            l,t=d;i=96+(l-0x81 if l<0xe0 else l-0xe0+31)*192+t-0x40
        req(0<=2*i<=len(self.ftd)-2,"metric index")
        m=self.c.get(c,(None,None))[1]
        if m is None:
            m=struct.unpack_from("<H",self.ftd,2*i)[0]
            g=struct.unpack_from("<H",self.fnt,2*i)[0]
            req(g!=0 or c in " \u3000","missing glyph")
        w=14-(m>>8);req(0<w<=14,"metric");return w
def layout(s,codec,minimum):
    req(s and all(s.split(" ")) and "\n" not in s,"whitespace")
    req(not(set(seq(s))-VIS),"unknown or dynamic control")
    units=[]
    for w in s.split(" "):
        if units and len(w)==1 and w in VIS:units[-1]+=" "+w
        else:units.append(w)
    measure=lambda s:sum(codec.width(c) for c in s)
    ls=[];line=""
    for w in units:
        req(measure(w)<=272,"indivisible unit")
        t=line+" "+w if line else w
        if measure(t)<=272:line=t
        else:ls.append(line);line=w
    ls.append(line);p=[ls[i:i+3] for i in range(0,len(ls),3)]
    while len(p)<minimum:
        i=next((i for i,x in enumerate(p) if len(x)>1),None)
        if i is not None:
            x=p[i];p[i:i+1]=[x[:-1],x[-1:]];continue
        i=next((i for i,x in enumerate(p) if len(x[0].split(" "))>1),None)
        req(i is not None,"native page count")
        us=p[i][0].split(" ");cut=len(us)//2
        while cut>0 and len(us[cut])==1 and us[cut] in VIS:cut-=1
        req(cut>0,"orphan icon")
        p[i:i+1]=[[" ".join(us[:cut])],[" ".join(us[cut:])]]
    req(" ".join(t for x in p for t in x)==s and all(measure(t)<=272 for x in p for t in x),"layout loss")
    return p
def compile(body,p,codec):
    ls=lines(body);jp="\n".join(x[2] for x in ls)
    req(len(ls)==p["jp_lines"] and fnv(jp)==p["jp_fnv"],"JP fingerprint")
    es=p["es"];req(fnv(es)==p["es_fnv"] and seq(jp)==seq(es),"ES fingerprint/control sequence")
    gap=[body[a[1]:c[0]] for a,c in zip(ls,ls[1:])]
    req(all(x in (b"",b"\x02") for x in gap),"opaque command")
    l,r=ls[0][0],ls[-1][1];req(body[r:r+1]==b"\x03","terminal")
    s=re.sub(r"\[([￥㍉⑫□△○×])\]",r"\1",es)
    pages=layout(s,codec,1+gap.count(b"\x02"))
    enc=b"\x02".join(b"".join(b"\x01"+codec.encode(t)+b"\x00" for t in x) for x in pages)
    return body[:l]+enc+body[r:]
def rebuild_start(raw,changes):
    members=st.assets(raw);hdr=bytearray(raw[:16+32*len(members)]);out=bytearray()
    for i,(n,d) in enumerate(members.items()):
        out.extend(changes.get(n,d));struct.pack_into("<I",hdr,16+32*i,len(out))
    v=bytes(hdr+out);req(st.assets(v)=={**members,**changes},"START rebuild");return v
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pack",type=Path);ap.add_argument("start",type=Path);ap.add_argument("dlc",type=Path,help="DLC ULJS00183 dir")
    ap.add_argument("output",type=Path);ap.add_argument("--allow-experimental",action="store_true",required=True)
    a=ap.parse_args();req(not a.output.exists(),"new output directory")
    pack=a.pack.read_bytes();start=a.start.read_bytes()
    req(sha(pack)==b.PACK_SHA and sha(start)==b.START_SHA,"original hashes")
    plan=json.loads((HERE/"PLAN_SIMPLE.json").read_text())
    scope=json.loads((HERE/"SCOPE.json").read_text())
    authorized={key(e) for e in scope["entries"]}
    req(len(authorized)==243,"scope")
    req(len(plan["entries"])==55,"plan count")
    sig="\n".join(sorted("|".join([x["key"],x["jp_fnv"],x["es_fnv"],str(x["jp_lines"])]) for x in plan["entries"]))
    req(fnv(sig)=="49ecabb2","plan signature")
    font=read(ROOT/"tools/font/v91_p02/glyph_manifest.json","bf0c6655c8ff0382b868d6a7d31886f42da26e57")
    raw=st.decode(start);codec=Codec(st.assets(raw),font)
    dlc={}
    for f in sorted(a.dlc.glob("DL_JP_*.EDAT")):
        z=st.get(f.read_bytes());dlc[sha(z)]=st.decode(z)
    req(len(dlc)==5,"five variants required")
    archives={"pack":pack,"base":raw,**dlc}
    members={k:pn.unpack_pack(v) if k=="pack" else st.assets(v) for k,v in archives.items()}
    loc=collections.defaultdict(list);bybody=collections.defaultdict(list)
    for label,mm in members.items():
        for name,data in mm.items():
            if not re.fullmatch(r"talk\d+(?:_jp)?\.dat",name):continue
            for i in range(struct.unpack_from("<I",data)[0]):
                h,o,body=pn.talk_record(data,i)
                loc[(name,i,h[1],o)].append((label,body))
                bybody[(h[1],body)].append((label,name,i,o))
    excluded={tuple([x[0],int(x[1]),int(x[2]),int(x[3],16)]) for x in plan["excluded_editorial_keys"]}
    changes=collections.defaultdict(lambda:collections.defaultdict(dict))
    for p in plan["entries"]:
        _,e,n,i,o=p["key"].split("|");e,i,o=int(e),int(i),int(o,16)
        req((n,i,e,o) in authorized,"outside scope")
        src=loc[(n,i,e,o)]
        req(src and len(set(t for _,t in src))==1,"ambiguous original")
        old=src[0][1];new=compile(old,p,codec)
        for label,name,idx,off in bybody[(e,old)]:
            req((name,idx,e,off) not in excluded,"other editorial key")
            prev=changes[label][name].get(idx)
            req(prev is None or prev==new,"conflicting copies")
            changes[label][name][idx]=new
    expected={"pack":219,"base":30,**{k:31 for k in dlc}}
    req({k:sum(map(len,v.values())) for k,v in changes.items()}==expected,"record count")
    result={}
    for k,mm in changes.items():
        rebuilt={n:b.rebuild_talk(members[k][n],v) for n,v in mm.items()}
        out=b.rebuild_pack(archives[k],rebuilt) if k=="pack" else rebuild_start(archives[k],rebuilt)
        rev={n:b.rebuild_talk(rebuilt[n],{i:pn.talk_record(members[k][n],i)[2] for i in vv}) for n,vv in mm.items()}
        restored=b.rebuild_pack(out,rev) if k=="pack" else rebuild_start(out,rev)
        req(restored==archives[k],"reverse")
        result[k]=out
    qa=json.loads((HERE/"QA.json").read_text())
    req(sha(result["pack"])==qa["pack_sha256_after"],"pack hash")
    a.output.mkdir()
    for k,out in result.items():(a.output/(k+".bin")).write_bytes(out)
    print(json.dumps({k:sha(v) for k,v in result.items()},indent=2))
if __name__=="__main__":main()
