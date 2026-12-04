#!/usr/bin/env python3
"""V92-P03: native continuation-page prototype, event 101, record 920.
Preserves exact dialogue words and all original non-text byte sequences.
Only tested statically. Never overwrite the original SCRIPTPACK.
"""
import argparse, hashlib, json, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"rom_hacking/v92_p01"))
import compile_master as cm
def require(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def paginate(s,columns=22,rows=3):
    require(s and "\n" not in s and "\0" not in s,"Expected a single text group")
    lines=[]
    while len(s)>columns:
        k=s.rfind(" ",0,columns)
        require(k>=0,"Long indivisible word: review layout")
        lines.append(s[:k+1]);s=s[k+1:]
    lines.append(s)
    return [lines[i:i+rows] for i in range(0,len(lines),rows)]
def jp_page(lines):
    return b"".join(b"\x01"+s.encode("cp932")+b"\x00" for s in lines)
def es_pages(pages,codec):
    return b"\x02".join(b"".join(b"\x01"+codec.encode(s)+b"\x00" for s in lines) for lines in pages)
def talk_record(b,i):
    n,m=struct.unpack_from("<II",b)
    base=8+32*n
    require(n==m and base<=len(b) and 0<=i<n,"Invalid TALK")
    a=struct.unpack_from("<III10H",b,8+32*i)
    off=base+a[0]
    end=base+struct.unpack_from("<I",b,8+32*(i+1))[0] if i+1<n else len(b)
    require(base<=off<=end<=len(b),"Invalid record bounds")
    return a,off,b[off:end]
def rebuild_talk(b,index,new):
    n=struct.unpack_from("<I",b)[0]
    base=8+32*n
    old=[talk_record(b,i)[2] for i in range(n)]
    header=bytearray(b[:base])
    first=struct.unpack_from("<I",b,8)[0]
    body=bytearray(b[base:base+first])
    for i,x in enumerate(old):
        struct.pack_into("<I",header,8+32*i,len(body))
        body.extend(new if i==index else x)
    out=bytes(header+body)
    for i,x in enumerate(old):
        a0,_,_=talk_record(b,i)
        a1,_,d1=talk_record(out,i)
        require(a0[1:]==a1[1:] and d1==(new if i==index else x),"TALK roundtrip")
    return out,n
def pack_rows(b):
    require(b[:8]==b"NISPACK\0","Not NISPACK")
    n=struct.unpack_from("<I",b,12)[0]
    require(0<n<1000 and 16+44*n<=len(b),"Bad directory")
    r=[]
    for i in range(n):
        t=16+44*i
        name=b[t:t+32].split(b"\0",1)[0].decode("ascii")
        o,l,aux=struct.unpack_from("<III",b,t+32)
        require(16+44*n<=o<=o+l<=len(b) and o%2048==0,"Bad resource")
        r.append((t,name,o,l,aux))
    require(len({x[1] for x in r})==n,"Duplicate resource")
    for (_,_,o,l,_),(_,_,o2,_,_) in zip(r,r[1:]):
        require(o2==(o+l+2047)//2048*2048 and not any(b[o+l:o2]),"Unexpected padding")
    require(r[-1][2]+r[-1][3]==len(b),"Unexpected trailing bytes")
    return r
def unpack_pack(b):
    return {name:b[o:o+l] for _,name,o,l,_ in pack_rows(b)}
def rebuild_pack(b,name,new):
    rr=pack_rows(b)
    out=bytearray(b[:rr[0][2]])
    for i,(t,nm,o,l,aux) in enumerate(rr):
        if i:out.extend(b"\0"*(-len(out)%2048))
        data=new if nm==name else b[o:o+l]
        struct.pack_into("<II",out,t+32,len(out),len(data))
        out.extend(data)
    out=bytes(out)
    require(unpack_pack(out)=={**unpack_pack(b),name:new},"NISPACK roundtrip")
    for t,nm,o,l,aux in rr:
        require(out[t:t+32]==b[t:t+32] and struct.unpack_from("<I",out,t+40)[0]==aux,"Directory metadata changed")
    return out
def build(pack,master,manifest,plan,qa,pager=paginate):
    require(sha(pack)==qa["source_pack_sha256"],"Wrong original pack")
    require(plan["master_blob"]==cm.MASTER_SHA and plan["font_manifest_blob"]==cm.FONT_SHA,"Plan source mismatch")
    require((plan["section"],plan["event"],plan["resource"],plan["record"],plan["offset"])==("CMP02",101,"talk01_jp.dat",920,"0x29CEB"),"Probe key")
    e=next(r for s in master["narrative"]["sections"] if s["id"]==plan["section"] for r in s["entries"] if r[:4]==[str(plan["event"]),plan["resource"],str(plan["record"]),plan["offset"]])
    def turns(s):return [t.split("\n")[1:] for t in s.strip().split("\n\n")[:2]]
    j,es=turns(e[6]),turns(e[7])
    require([len(t) for t in j]==[3,11] and [len(t) for t in es]==[2,6],"Unexpected editorial turns")
    require([v for g in plan["groups"] for v in g["jp"]]==[v for t in j for v in t],"JP text mismatch")
    require(" ".join(g["es"] for g in plan["groups"])==" ".join(v for t in es for v in t),"ES text mismatch")
    codec=cm.Codec(manifest)
    resources=unpack_pack(pack);b=resources[plan["resource"]]
    require(sha(b)==qa["source_talk_sha256"],"Wrong TALK resource")
    a,off,old=talk_record(b,plan["record"])
    require(a[1]==plan["event"] and off==int(plan["offset"],16) and sha(old)==qa["source_record_sha256"],"Wrong native record")
    patches=[];cursor=0;pieces=[];page_count=0
    for g in plan["groups"]:
        oldpage=jp_page(g["jp"])
        require(old.count(oldpage)==1,"Ambiguous original page")
        start=old.index(oldpage);end=start+len(oldpage)
        require(start>=cursor and end<len(old) and old[end] in (2,3),"Unexpected page boundaries")
        pages=pager(g["es"])
        require(pages==g["pages"] and "".join(x for page in pages for x in page)==g["es"],"Pagination text loss")
        require(all(codec.decode(codec.encode(x))==x for page in pages for x in page),"Encoding loss")
        new=es_pages(pages,codec);pieces.extend([old[cursor:start],new]);patches.append((oldpage,new));cursor=end;page_count+=len(pages)
    pieces.append(old[cursor:]);record=b"".join(pieces)
    restored=record
    for src,dst in patches:
        require(restored.count(dst)==1,"Ambiguous reverse patch")
        restored=restored.replace(dst,src,1)
    require(restored==old and page_count==qa["generated_pages"] and sha(record)==qa["patched_record_sha256"],"Record QA")
    newtalk,n=rebuild_talk(b,plan["record"],record)
    require(n==970 and sha(newtalk)==qa["patched_talk_sha256"],"TALK QA")
    result=rebuild_pack(pack,plan["resource"],newtalk)
    require(sha(result)==qa["patched_pack_sha256"],"NISPACK QA")
    return result
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original_scriptpack",type=Path)
    ap.add_argument("output",type=Path)
    a=ap.parse_args()
    require(a.original_scriptpack.resolve()!=a.output.resolve(),"Refusing original overwrite")
    plan=cm.read_pinned(HERE/"PAGE_PLAN.json","bbb11bc0c92789e6b96f31af24658c64e5a596a4")
    qa=cm.read_pinned(HERE/"QA_PAGINATION.json","7a450003ed882612dd7e3db4d182e9192755a7cd")
    result=build(a.original_scriptpack.read_bytes(),cm.read_pinned(cm.MASTER,cm.MASTER_SHA),cm.read_pinned(cm.FONT,cm.FONT_SHA),plan,qa)
    a.output.write_bytes(result)
    print(json.dumps({"bytes":len(result),"sha256":sha(result),"generated_pages":14,"runtime_certified":False},indent=2))
if __name__=="__main__":main()
