#!/usr/bin/env python3
"""Developer-only RC11T asset recovery and RC12F build preflight.

Reads Go embed.FS descriptors in an amd64 PE file, verifies each embedded
Go notsha256/128 fingerprint, then checks the known legacy payloads. No game ISO,
no original DLC, and no downloaded executable are used or distributed.
"""
import argparse, hashlib, json, pathlib, re, struct, zlib, subprocess, os

BASE_SRC="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
BASE_DST="0ae0306931827e5a602e6a0f96af42b8ff90163bee20363491c504fa9df400e6"
BASE_DELTA="7878612e110d8b621311b7fe01dbb5c77e9a44ae8aceb4b80e1028cdc932d164"
DLC_DELTAS={
"f172edc35bcd9bc6948fdae36d456be53c7254ed6bb0c79a01285d4710adfd34",
"a2e46ba650e5d08337f0663d5a6506e9a75b662fa6e1d55a76e34db5ea70749f",
"3fa71d87845f8524efecc40fcae8963d86e72f189a6868d3e555b37c8cb8645b",
"b3fc133b737652b145ba995ab73fb9494333c7ce7561b48e9d1fd8e7ed47bb42",
"0beed502d417727a4cc7fbdf488054a70121f7ef55111200f200f0775aa23c63"}
GRAPHICS="d6c3bc625e64bcd3c2cdd220c68db4de9e0b32c53dece5e8357fea3aa3cd699b"
INTRO="5840a3beccc25b54fad56654e9392089eba817bc5d48c23afc7aecf8dad8b3a8"
def sha(data):return hashlib.sha256(data).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def embedded_assets(data):
    need(data[:2]==b"MZ","Not a PE")
    pe=struct.unpack_from("<I",data,60)[0]
    need(data[pe:pe+4]==b"PE\0\0","PE signature")
    machine,n,_,_,_,optlen,_=struct.unpack_from("<HHIIIHH",data,pe+4)
    opt=pe+24
    need(machine==0x8664 and struct.unpack_from("<H",data,opt)[0]==0x20b,"Requires PE32+ AMD64")
    base=struct.unpack_from("<Q",data,opt+24)[0]
    sections=[]
    for i in range(n):
        p=opt+optlen+i*40
        vs,va,rs,ro=struct.unpack_from("<IIII",data,p+8)
        need(ro+rs<=len(data),"Truncated PE section")
        sections.append((base+va,ro,rs))
    def at(va,size):
        for v,r,n in sections:
            if 0<=va-v<=n and 0<=size<=n-(va-v):return data[r+va-v:r+va-v+size]
        return None
    # An embed.FS record is 48 bytes: two Go strings and complemented SHA256[:16].
    # Search only actual file names then use VA references; a string literal
    # alone is insufficient evidence of a file. No execution of input EXE.
    matches={}
    for v,r,n in sections:
        chunk=data[r:r+n]
        for m in re.finditer(rb"assets/[A-Za-z0-9_.-]{1,100}",chunk):
            # The linker can concatenate names with adjacent strings.
            # Test every prefix length against the actual descriptor.
            va=v+m.start()
            pointer=struct.pack("<Q",va)
            for sv,sr,sn in sections:
                pos=sr
                while True:
                    pos=data.find(pointer,pos,sr+sn)
                    if pos<0:break
                    q=pos;pos+=1
                    if q%8 or q+48>sr+sn:continue
                    _,nl,dv,dl=struct.unpack_from("<QQQQ",data,q)
                    if not 7<nl<=len(m.group()) or not 0<dl<=64*1024*1024:continue
                    name=m.group()[:nl].decode("ascii")
                    content=at(dv,dl)
                    if content is None or bytes(x^255 for x in hashlib.sha256(content).digest()[:16])!=data[q+32:q+48]:continue
                    if name in matches:need(matches[name]==content,"Conflicting embedded file: "+name)
                    matches[name]=content
    return matches

def verify_delta(data,p):
    # Verify full gzip, D2DP1 op stream, sizes, copy bounds, exact end.
    d=zlib.decompressobj(31)
    raw=d.decompress(data,128*1024*1024+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)<=128*1024*1024,"Invalid or oversized gzip")
    need(raw[:6]==b"D2DP1\0","Delta magic")
    src=int(p["source_bytes"]);dst=int(p["target_bytes"]);i=6;total=0
    while i<len(raw):
        op=raw[i];i+=1
        if op==0:
            need(i==len(raw) and total==dst,"Delta end/size")
            return
        if op==1:
            a,n=struct.unpack_from("<QI",raw,i);i+=12
            need(n>0 and a+n<=src,"Copy bounds")
        elif op==2:
            n=struct.unpack_from("<I",raw,i)[0];i+=4
            need(n>0 and i+n<=len(raw),"Literal bounds");i+=n
        else:raise ValueError("Invalid delta op")
        total+=n;need(total<=dst,"Output overflow")
    raise ValueError("Missing delta end")

def check_bundle(assets):
    manifest=json.loads(assets["assets/manifest.json"])
    base=manifest["base"]
    need((base["source_sha256"],base["target_sha256"],base["source_bytes"],base["target_bytes"])==(BASE_SRC,BASE_DST,854360064,862767104),"Wrong base version")
    def verify(p):
        fn=p["delta"]
        need(re.fullmatch(r"[A-Za-z0-9_.-]+",fn) is not None,"Unsafe delta name")
        for key in ["source_sha256","target_sha256"]:need(re.fullmatch("[a-f0-9]{64}",p[key]) is not None,key)
        b=assets["assets/"+fn];verify_delta(b,p);return sha(b)
    need(verify(base)==BASE_DELTA,"Base delta differs from RC11O")
    dlc=manifest["dlc"];font=manifest["font_dlc"]
    need(len(dlc)==5 and len(font)==5,"Missing DLC variants")
    need({verify(p) for p in dlc}==DLC_DELTAS,"Legacy DLC delta hashes")
    seen=[]
    for p in dlc:
        seen+=list(range(p["first"],p["last_exclusive"]))
        q=[f for f in font if (f["first"],f["last_exclusive"],f["source_sha256"],f["source_bytes"])==(p["first"],p["last_exclusive"],p["target_sha256"],p["target_bytes"])]
        need(len(q)==1,"Font DLC mismatch");verify(q[0])
    need(sorted(seen)==list(range(18)),"DLC coverage")
    f=manifest["font_base"]
    need((f["offset"],f["size_offset"],f["capacity"],f["source_sha256"])==(511639552,52920,5012594,"b018f6c5e6569e06afc602dee43e6db6da31c8fe7cfbab432cd7ad8b3fb90925"),"Font base mismatch")
    need(f["source_bytes"]<=f["capacity"] and f["target_bytes"]<=f["capacity"],"Font extent")
    verify(f)
    need(manifest["param_pbp_sha256"]=="84f9786496dd920b45c68d8b09be96bfaa4886a768193ee38e6272319dbf60d6","PARAM.PBP mismatch")
    need(assets["assets/background.png"][:8]==b"\x89PNG\r\n\x1a\n","UI background missing")
    return manifest

def main():
    p=argparse.ArgumentParser();p.add_argument("rc11t",type=pathlib.Path);p.add_argument("source",type=pathlib.Path,help="RC12F patcher/windows directory");p.add_argument("--build",action="store_true");a=p.parse_args()
    exe=a.rc11t.read_bytes();assets=embedded_assets(exe)
    check_bundle(assets)
    for name,expected in [("chapter_overlay.json",GRAPHICS),("approved_prologue.json",INTRO)]:
        need(sha((a.source/"assets"/name).read_bytes())==expected,"Invalid graphics asset: "+name)
    # Copy only after every gate above passes. Keep graphics from RC12F.
    for name,b in assets.items():
        if name in ("assets/chapter_overlay.json","assets/approved_prologue.json"):continue
        dst=a.source/name
        if dst.exists():need(dst.read_bytes()==b,"Conflict: "+name)
        else:dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(b)
    print(json.dumps({"source_exe_sha256":sha(exe),"recovered_assets":{n:sha(b) for n,b in sorted(assets.items())},"build_requested":a.build},indent=2))
    if a.build:
        env=dict(os.environ,GOOS="windows",GOARCH="amd64",CGO_ENABLED="0",GO111MODULE="off")
        output=a.source/"Disgaea2_Parcheador_Beta_RC12F.exe"
        need(not output.exists(),"Output already exists")
        subprocess.run(["go","build","-trimpath","-ldflags=-s -w -H=windowsgui","-o",str(output.resolve()),"."],cwd=a.source,env=env,check=True)
        print("Cross-compiled candidate:",output,sha(output.read_bytes()))
        print("Not a certified release; run Windows and PPSSPP tests.")
if __name__=="__main__":main()
