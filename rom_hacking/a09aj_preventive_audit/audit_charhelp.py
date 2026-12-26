#!/usr/bin/env python3
"""QA read-only for the A09AJ charhelp indirection. No assets or ISO output.
56 bytes is a provisional quarantine threshold, not a certified buffer size.
"""
import argparse, collections, csv, hashlib, json, mmap, re, struct
from pathlib import Path

BANK_OFFSET = 0x18F000
BANK_STRIDE = 112
A09AJ_ISO = "a50346d8e42047ce6e6812725cbb8a7e17049f4e366d28837be440921997e2c4"
JP_ISO = "afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"

def require(ok, msg):
    if not ok: raise ValueError(msg)

def iso_files(data):
    # ISO9660 primary volume descriptor, directory records; check both endians.
    p = 16*2048
    require(data[p:p+6] == b"\x01CD001", "PVD not found")
    def fields(r):
        le, be = struct.unpack_from("<I",r,2)[0], struct.unpack_from(">I",r,6)[0]
        sz, szbe = struct.unpack_from("<I",r,10)[0],struct.unpack_from(">I",r,14)[0]
        require(le==be and sz==szbe and le*2048+sz<=len(data), "Invalid ISO extent")
        return le*2048,sz
    found={}
    def walk(loc,sz,dirpath):
        end=loc+sz
        while loc<end:
            n=data[loc]
            if not n:
                loc=(loc//2048+1)*2048;continue
            r=data[loc:loc+n];loc+=n
            require(len(r)>=34 and loc<=end,"Invalid directory record")
            name=r[33:33+r[32]]
            if name in (b"\0",b"\1"):continue
            name=name.decode("ascii").split(";")[0].upper()
            path=dirpath+"/"+name
            off,size=fields(r)
            if r[25]&2: walk(off,size,path)
            else:
                require(path not in found,"Duplicate ISO path")
                found[path]=(off,size)
    walk(*fields(data[p+156:p+190]),"")
    return found

def get(data,files,path):
    off,n=files[path];return data[off:off+n]

def decode_lzs(s):
    require(s[:4]==b"dat\0" and len(s)>=16,"Invalid LZS")
    size,packed=struct.unpack_from("<II",s,4);marker=s[12]
    require(packed==len(s)-4,"LZS size mismatch")
    out=bytearray();i=16
    while i<len(s):
        b=s[i];i+=1
        if b!=marker:out.append(b);continue
        require(i<len(s),"Truncated escape")
        d=s[i];i+=1
        if d==marker:out.append(marker);continue
        require(i<len(s),"Truncated copy")
        n=s[i];i+=1
        if d>marker:d-=1
        require(0<d<=len(out) and n>0,"Invalid LZ copy")
        out.extend((out[-d:]*((n+d-1)//d))[:n])
        require(len(out)<=size,"LZS output overflow")
    require(len(out)==size,"LZS output size mismatch")
    return bytes(out)

def get_charhelp(start):
    raw=decode_lzs(start);count=struct.unpack_from("<I",raw)[0]
    base=16+32*count;pos=base;result=None
    require(0<count<1000 and base<=len(raw),"Invalid archive")
    for j in range(count):
        t=16+32*j;end=base+struct.unpack_from("<I",raw,t)[0]
        require(pos<=end<=len(raw),"Invalid member extent")
        name=raw[t+4:t+32].split(b"\0",1)[0].lower()
        if name==b"charhelp.dat":
            require(result is None,"Duplicate charhelp");result=raw[pos:end]
        pos=end
    require(pos==len(raw) and result is not None,"Archive incomplete")
    return result

def payload(field, label):
    require(b"\0" in field,f"{label}: missing NUL")
    string,pad=field.split(b"\0",1)
    require(not any(pad),f"{label}: nonzero padding")
    return string

def classify(n,limit):
    if n>=66:return "GE66_RISK"
    if n>=64:return "GE64_RISK"
    if n>limit:return "BOUNDARY_UNVERIFIED"
    return "WITHIN_PROVISIONAL_LIMIT"

def audit(original,table,eboot,offset= BANK_OFFSET,limit=56,first=33,last=198):
    require(len(original)==len(table)==24784,"Unexpected charhelp size")
    require(original[:8]==table[:8]==struct.pack("<II",163,163),"Unexpected header")
    require(eboot[:4]==b"\x7fELF","Expected decrypted ELF in EBOOT")
    require(0<=offset and 0<=first<=last and offset+(last+1)*BANK_STRIDE<=len(eboot),"Invalid pool range")
    rows=[]
    for r in range(163):
        for c in range(3):
            pos=8+152*r+50*c
            jp=payload(original[pos:pos+50],f"JP {r}/{c}")
            physical=payload(table[pos:pos+50],f"ES {r}/{c}")
            require(bool(jp)==bool(physical),f"Nonempty inventory changed: {r}/{c}")
            token=re.fullmatch(rb"~@(\d{4})@~",physical)
            idx=None;address=None;value=physical
            if token:
                idx=int(token.group(1));require(first<=idx<=last,f"Unexpected token {idx}")
                address=offset+idx*BANK_STRIDE
                value=payload(eboot[address:address+BANK_STRIDE],f"pool {idx}")
                require(bool(value) and not value.startswith(b"~@"),f"Invalid resolved value {idx}")
            elif physical.startswith(b"~@"):raise ValueError(f"Malformed token {r}/{c}")
            rows.append(dict(record=r,field=c,charhelp_offset=hex(pos),token=idx,
                 eboot_offset=hex(address) if address is not None else None,
                 jp_bytes=len(jp),actual_bytes=len(value),including_nul=len(value)+1,
                 state=classify(len(value),limit),resolved_sha256=hashlib.sha256(value).hexdigest()))
    require(original[:8]==table[:8],"Header changed")
    return rows

def summarize(rows,limit):
    refs=[r for r in rows if r["token"] is not None]
    populated=[r for r in rows if r["actual_bytes"]]
    risk=[r for r in populated if r["actual_bytes"]>limit]
    s={"records":len(set(r["record"] for r in rows)),"fields":len(rows),
       "nonempty_fields":len(populated),"empty_fields":len(rows)-len(populated),
       "native_nonempty":len(populated)-len(refs),"extended_references":len(refs),
       "unique_extended_slots":len({r["token"] for r in refs}),
       "largest_encoded_bytes":max(r["actual_bytes"] for r in rows),
       "max_jp_bytes":max(r["jp_bytes"] for r in rows),
       "provisional_limit_excluding_nul":limit,"over_limit_fields":len(risk),
       "over_limit_records":len({r["record"] for r in risk}),
       "over_limit_unique_slots":len({r["token"] for r in risk if r["token"] is not None}),
       "ge64_fields":sum(r["actual_bytes"]>=64 for r in rows),
       "ge64_records":len({r["record"] for r in rows if r["actual_bytes"]>=64}),
       "ge66_fields":sum(r["actual_bytes"]>=66 for r in rows),
       "ge66_records":len({r["record"] for r in rows if r["actual_bytes"]>=66}),
       "distribution":dict(collections.Counter(r["state"] for r in populated)),
       "static_release_gate":"FAIL" if risk else "PASS_PROVISIONAL_ONLY"}
    return s

def main():
    ap=argparse.ArgumentParser(__doc__)
    ap.add_argument("original",type=Path);ap.add_argument("candidate",type=Path)
    ap.add_argument("--bank-offset",type=lambda x:int(x,0),default=BANK_OFFSET)
    ap.add_argument("--first",type=int,default=33);ap.add_argument("--last",type=int,default=198)
    ap.add_argument("--limit",type=int,default=56)
    ap.add_argument("--csv",type=Path,required=True);ap.add_argument("--json",type=Path,required=True)
    a=ap.parse_args();require(1<=a.limit<=56,"Do not increase threshold without new evidence")
    with a.original.open("rb") as fo,a.candidate.open("rb") as fc, mmap.mmap(fo.fileno(),0,access=mmap.ACCESS_READ) as orig,mmap.mmap(fc.fileno(),0,access=mmap.ACCESS_READ) as cand:
        osh=hashlib.sha256(orig).hexdigest();csh=hashlib.sha256(cand).hexdigest()
        require(osh==JP_ISO,"Unexpected original JP hash")
        origf=iso_files(orig);candf=iso_files(cand)
        start="/PSP_GAME/USRDIR/START_JP.LZS";boot="/PSP_GAME/SYSDIR/EBOOT.BIN"
        o=get_charhelp(get(orig,origf,start));t=get_charhelp(get(cand,candf,start));e=get(cand,candf,boot)
        rows=audit(o,t,e,a.bank_offset,a.limit,a.first,a.last)
        # On the exact A09AJ reference the known 56-byte zombie must resolve correctly.
        z=next(r for r in rows if (r["record"],r["field"])==(59,2))
        if csh==A09AJ_ISO:require(z["token"]==113 and z["actual_bytes"]==56 and z["eboot_offset"]=="0x192170","Zombie anchor mismatch")
        # Negative regression: substitute a synthetic oversized payload in MEMORY only.
        mutated=bytearray(e);p=int(z["eboot_offset"],16);mutated[p:p+BANK_STRIDE]=b"X"*66+b"\0"*(BANK_STRIDE-66)
        test=audit(o,t,mutated,a.bank_offset,a.limit,a.first,a.last)
        nz=next(r for r in test if (r["record"],r["field"])==(59,2))
        require(nz["actual_bytes"]==66 and nz["state"]=="GE66_RISK","Negative test failed")
        result=summarize(rows,a.limit)
        result.update(original_sha256=osh,candidate_sha256=csh,bank_offset=hex(a.bank_offset),bank_stride=BANK_STRIDE,
                      reference_zombie=z,synthetic_66_byte_regression_detected=True,
                      note="Static gate only: runtime buffer limits and DLC variants not certified.")
    with a.csv.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    a.json.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 1 if result["static_release_gate"]=="FAIL" else 0

if __name__=="__main__":raise SystemExit(main())
