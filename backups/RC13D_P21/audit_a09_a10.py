#!/usr/bin/env python3
"""A09/A10 diagnostic, no ISO writes. Exact A07 required for real font metrics.
Numeric ranges are stress hypotheses until native callers/field widths are verified.
"""
import argparse, functools, hashlib, json, pathlib, re, runpy, struct
HERE=pathlib.Path(__file__).resolve().parent
A07="e01cacafe1f073b6f2022284d060610ae11a661ba2d9989ed0b13bb28e64ac6b"
JP_START="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"
JP_DB="e6789528c9ac5d54f36c5fb2dde44ef435771c58833fd8123bbcbc9e7d00a9fd"
R=runpy.run_path(str(HERE.parent/"RC13D_P20"/"rebuild.py"))
A=runpy.run_path(str(HERE/"rebuild_a07.py"))
GEO={317:"消",318:"赤",319:"緑",320:"青",321:"黄",322:"紫",323:"水",324:"白",325:"黒",807:"パネル"}
COLORS=(b"Rojo",b"Verde",b"Azul",b"Amarillo",b"Morado",b"Celeste",b"Blanco",b"Negro")
def req(ok,msg):
    if not ok:raise ValueError(msg)
def records(b):
    p=8; out=[]
    for k in range(struct.unpack_from("<I",b)[0]):
        e=b.find(b"\0\0",p);req(e>=0,"DB terminator")
        out.append(b[p:e]);p=e+2
    return out
def widest_unsigned(limit, measure, prefix=b"", suffix=b""):
    if type(limit) is not int or limit<0: raise ValueError("invalid limit")
    def step(prev,c):
        return measure(prev+c)-measure(prev) if prev else measure(c)
    bound=str(limit)
    @functools.lru_cache(None)
    def solve(i,tight,started,last):
        if i==len(bound):
            tail=b"" if started else b"0"
            return measure(last+tail+suffix)-measure(last),tail
        best=None
        for j in range((int(bound[i]) if tight else 9)+1):
            t=tight and j==int(bound[i])
            if not started and j==0:
                cost,seq=solve(i+1,t,False,last)
            else:
                c=bytes([48+j])
                w,tail=solve(i+1,t,True,c)
                cost,seq=step(last,c)+w,c+tail
            if best is None or cost>best[0]:best=cost,seq
        return best
    w,seq=solve(0,True,False,prefix[-1:])
    req(w+measure(prefix)==measure(prefix+seq+suffix),"measurement not pair-additive")
    return w+measure(prefix),prefix+seq+suffix
def read(p,off,n):
    with p.open("rb") as f:f.seek(off);b=f.read(n)
    req(len(b)==n,"short read");return b
def jp_audit(start):
    req(len(start)==5012594 and R["sha"](start)==JP_START,"JP START mismatch")
    db=R["inner"](R["decode"](start))["InProgramTxtDB.dat"]
    req(R["sha"](db)==JP_DB,"JP DB mismatch")
    r=records(db)
    req(len(r)==1105,"JP count")
    req(all(r[i].decode("cp932")==v for i,v in GEO.items()),"original GEO IDs")
    return {"geo":{i:r[i].decode("cp932") for i in GEO},
            "register_labels":{i:r[i].decode("cp932") for i in range(997,1016)},
            "semantic_status":"ID317 is distinct from the eight colors; runtime consumers unverified"}
def a07_audit(p):
    req(p.stat().st_size==862769152 and R["file_sha"](p)==A07,"A07 mismatch")
    rawsize=read(p,52920,8)
    size=struct.unpack("<I",rawsize[:4])[0]
    req(size==struct.unpack(">I",rawsize[4:])[0],"ISO9660 size mismatch")
    db=R["inner"](R["decode"](read(p,511639552,size)))["InProgramTxtDB.dat"]
    r=records(db);req(len(r)==1105,"A07 DB count")
    req(r[317]==b"Borrar" and tuple(r[318:326])==COLORS and r[807]==b"Panel ","A01 text regression")
    e=read(p,859052032,3717056)
    req(R["sha"](e)==A["ELF_AFTER"],"A07 ELF mismatch")
    phoff=struct.unpack_from("<I",e,28)[0]
    ph=[struct.unpack_from("<8I",e,phoff+32*i) for i in range(4)]
    def measure(b):return A["measure"](e,ph,b)
    def expand(b):
        m=re.fullmatch(rb"~@([0-9]{4})@~",b)
        if not m:return b
        i=int(m[1]);req(i<1665,"unknown bank ID")
        s=e[0x18f000+112*i:0x18f000+112*(i+1)]
        req(b"\0" in s and s[0],"empty/unterminated bank record")
        return s.split(b"\0",1)[0]
    labels={i:measure(expand(r[i])) for i in (*range(997,1013),1015)}
    req(struct.unpack_from("<I",e,0x120b58)[0]==0x240401bc,"A04 numeric anchor regression")
    stress={}
    for bits in (16,32,64):
        for kind,limit,prefix in (("unsigned",2**bits-1,b""),("signed_negative",2**(bits-1),b"-"),("signed_positive",2**(bits-1)-1,b"")):
            w,s=widest_unsigned(limit,measure,prefix)
            stress[f"{kind}_{bits}"]={"advance":w,"witness":s.decode("ascii"),"gaps_by_id":{i:444-w-(28+v) for i,v in labels.items()}}
    percent_w,percent=widest_unsigned(100,measure,suffix=b"%")
    return {"label_advances":labels,"numeric_stress_NOT_native_limits":stress,
            "percent_ascii_stress":{"advance":percent_w,"witness":percent.decode()},
            "geo_color_composition":[(r[807]+c).decode() for c in COLORS],
            "geo_special":r[317].decode(),
            "native_consumer_limits_verified":False,"visual_verified":False,"modified":False}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jp-start",type=pathlib.Path)
    p.add_argument("--a07",type=pathlib.Path)
    a=p.parse_args()
    req(a.jp_start is not None or a.a07 is not None,"supply at least one verified input")
    out={}
    if a.jp_start:out["original"]=jp_audit(a.jp_start.read_bytes())
    if a.a07:out["candidate"]=a07_audit(a.a07)
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":
    req(__debug__,"assertions required");main()
