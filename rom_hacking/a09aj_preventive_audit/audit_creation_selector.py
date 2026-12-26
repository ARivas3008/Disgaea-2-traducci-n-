#!/usr/bin/env python3
"""Read-only A09AJ creation-selector audit; scope = generic six-rank families.
No changes to images, text, sprites, savegames or ISO.
"""
import argparse, collections, csv, hashlib, json, mmap, re, struct
from pathlib import Path
from audit_charhelp import (BANK_OFFSET, BANK_STRIDE, JP_ISO, A09AJ_ISO,
                            iso_files, get, decode_lzs, payload, classify, require)

ANCHORS = [
 (0xf0ba0,0xf0bf8,"f65696dceb94c102315d9a4eadf279517c6fa9ea03cc712f0148958c98db7235"),
 (0x13033c,0x130344,"5382b4ca540880071b895cdea2bd75173f378d40e9c39c289c8ca18ce91ef085"),
 (0x13038c,0x130394,"1c152e445368cc54130744b911f5dfdbe93d427cc8bdb7c8b3a76f1cf19fa86a"),
 (0x130460,0x130474,"f7a7bce62cf0d0775849e0490bbd9b7cfe27d91997b24f680f471bd3fac1f199"),
 (0x130540,0x130554,"9b1f9cb91d3f9ee7ae34995978e8b1128faee5f08b3b654d1c3ad0361c719035"),
]
def read_members(start):
    raw=decode_lzs(start);count=struct.unpack_from("<I",raw)[0]
    base=16+32*count;pos=base;result={}
    require(0<count<1000 and base<=len(raw),"Invalid START archive")
    for j in range(count):
        t=16+32*j;end=base+struct.unpack_from("<I",raw,t)[0]
        require(pos<=end<=len(raw),"Invalid member extent")
        name=raw[t+4:t+32].split(b"\0",1)[0].lower()
        if name in (b"char.dat",b"charhelp.dat"):
            require(name not in result,"Duplicate member")
            result[name]=raw[pos:end]
        pos=end
    require(pos==len(raw) and len(result)==2,"Incomplete START")
    return result

def u16(b,p):return struct.unpack_from("<H",b,p)[0]
def profile_char(b):
    require(len(b)==123008 and b[:8]==struct.pack("<II",500,500),"Unknown char.dat profile")
    return [b[8+246*i:8+246*(i+1)] for i in range(500)]
def profile_help(b):
    require(len(b)==24784 and b[:8]==struct.pack("<II",163,163),"Unknown charhelp.dat profile")
    ids=collections.defaultdict(list)
    for i in range(163):
        ids[u16(b,8+152*i+150)].append(i)
    return ids

def creation_families(original_chars):
    groups={}
    for i,r in enumerate(original_chars):
        cid=u16(r,76);group=u16(r,84)
        if 1010<=cid<=2240 and cid%10==0 and cid==group and i+5<len(original_chars):
            if all(u16(original_chars[i+j],76)==cid+j and u16(original_chars[i+j],84)==group for j in range(6)):
                require(group not in groups,f"Duplicate six-rank family {group}")
                groups[group]=i
    require(len(groups)==39,"Native six-rank catalogue changed; review profile")
    return groups

def audit_selector(oj,ej,oh,eh,eboot,limit=56):
    require(eboot[:4]==b"\x7fELF","Not decrypted ELF")
    for lo,hi,digest in ANCHORS:
        require(hashlib.sha256(eboot[lo:hi]).hexdigest()==digest,f"Creation/lookup code changed at {lo:#x}; review profile explicitly")
    jj=profile_char(oj);ee=profile_char(ej);jh=profile_help(oh);sh=profile_help(eh)
    groups=creation_families(jj);rows=[]
    for gid,start in groups.items():
        # All six rank IDs, animation IDs and help group IDs preserved.
        for k in range(6):
            require(jj[start+k][76:86]==ee[start+k][76:86],f"Rank identity changed: {gid}/{k}")
        require(len(jh[gid])==len(sh[gid])==1,f"Unknown or ambiguous help ID {gid}")
        jrow=jh[gid][0];erow=sh[gid][0]
        require(jrow==erow,f"Help index changed: {gid}")
        for c in range(3):
            p=8+152*erow+50*c
            jp=payload(oh[p:p+50],f"JP creation {gid}/{c}")
            physical=payload(eh[p:p+50],f"ES creation {gid}/{c}")
            require(bool(jp)==bool(physical),f"Nonempty inventory changed: {gid}/{c}")
            tok=re.fullmatch(rb"~@(\d{4})@~",physical)
            idx=None;offset=None;value=physical
            if tok:
                idx=int(tok.group(1));require(33<=idx<=198,f"Unexpected token {idx}")
                offset=BANK_OFFSET+idx*BANK_STRIDE
                require(offset+BANK_STRIDE<=len(eboot),"Pool out of bounds")
                value=payload(eboot[offset:offset+BANK_STRIDE],f"pool {idx}")
                require(bool(value) and not value.startswith(b"~@"),f"Invalid resolved string {idx}")
            elif physical.startswith(b"~@"):raise ValueError(f"Malformed token {gid}/{c}")
            rows.append(dict(class_id=gid,rank_ids=";".join(str(gid+j) for j in range(6)),
                 first_char_record=start,animation_id=u16(jj[start],78),help_record=erow,
                 field=c,charhelp_offset=hex(p),token=idx,eboot_offset=hex(offset) if offset else None,
                 jp_bytes=len(jp),actual_bytes=len(value),including_nul=len(value)+1,
                 state=classify(len(value),limit),resolved_sha256=hashlib.sha256(value).hexdigest()))
    return rows

def summarize(rows,limit):
    risks=[r for r in rows if r["actual_bytes"]>limit]
    severe=[r for r in rows if r["actual_bytes"]>=66]
    ge64=[r for r in rows if r["actual_bytes"]>=64]
    return dict(scope="Creation selector: generic six-rank families, not all entities",
        families=len(set(r["class_id"] for r in rows)),rank_records=6*len(set(r["class_id"] for r in rows)),
        help_fields=len(rows),nonempty_fields=sum(bool(r["actual_bytes"]) for r in rows),
        extended_refs=sum(r["token"] is not None for r in rows),
        distinct_extended_slots=len({r["token"] for r in rows if r["token"] is not None}),
        max_jp_bytes=max(r["jp_bytes"] for r in rows),max_actual_bytes=max(r["actual_bytes"] for r in rows),
        provisional_limit_bytes_excluding_nul=limit,
        over_limit_fields=len(risks),over_limit_classes=len({r["class_id"] for r in risks}),
        over_limit_unique_slots=len({r["token"] for r in risks}),
        ge64_fields=len(ge64),ge64_classes=len({r["class_id"] for r in ge64}),
        ge66_fields=len(severe),ge66_classes=len({r["class_id"] for r in severe}),
        high_priority_class_ids=sorted({r["class_id"] for r in severe}),
        distribution=dict(collections.Counter(r["state"] for r in rows)),
        static_gate="FAIL" if risks else "PASS_PROVISIONAL_ONLY",
        note="Risk only, not proof of a rendering failure. The six-rank family inventory is not a dynamic unlock list.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original",type=Path);ap.add_argument("candidate",type=Path)
    ap.add_argument("--csv",required=True,type=Path);ap.add_argument("--json",required=True,type=Path)
    a=ap.parse_args()
    with a.original.open("rb") as fo,a.candidate.open("rb") as fc,mmap.mmap(fo.fileno(),0,access=mmap.ACCESS_READ) as orig,mmap.mmap(fc.fileno(),0,access=mmap.ACCESS_READ) as cand:
        osh=hashlib.sha256(orig).hexdigest();csh=hashlib.sha256(cand).hexdigest()
        require(osh==JP_ISO,"Unexpected original JP hash")
        of=iso_files(orig);cf=iso_files(cand)
        st="/PSP_GAME/USRDIR/START_JP.LZS";boot="/PSP_GAME/SYSDIR/EBOOT.BIN"
        o=read_members(get(orig,of,st));v=read_members(get(cand,cf,st));e=get(cand,cf,boot)
        rows=audit_selector(o[b"char.dat"],v[b"char.dat"],o[b"charhelp.dat"],v[b"charhelp.dat"],e)
        z=next(r for r in rows if r["class_id"]==2030 and r["field"]==2)
        require(z["help_record"]==59 and z["token"]==113,"Known zombie relation not found")
        if csh==A09AJ_ISO:require(z["actual_bytes"]==56,"A09AJ zombie byte length mismatch")
        mut=bytearray(e);p=int(z["eboot_offset"],16)
        mut[p:p+BANK_STRIDE]=b"X"*66+b"\0"*(BANK_STRIDE-66)
        neg=audit_selector(o[b"char.dat"],v[b"char.dat"],o[b"charhelp.dat"],v[b"charhelp.dat"],mut)
        nz=next(r for r in neg if r["class_id"]==2030 and r["field"]==2)
        require(nz["actual_bytes"]==66 and nz["state"]=="GE66_RISK","Regression guard failed")
        result=summarize(rows,56)
        result.update(original_sha256=osh,candidate_sha256=csh,lookup_procedure="EBOOT+0xF0BA0, help ID at record+0x96",
            selector_call_site="EBOOT+0x13033C, class family ID from char record+0x54",
            selector_fields_offsets=["0x0","0x32","0x64"],rank_identity_checks=234,
            code_profile_verified=True,zombie=z,synthetic_66_bytes_detected=True)
    with a.csv.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    a.json.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
    return 1 if result["static_gate"]=="FAIL" else 0
if __name__=="__main__":raise SystemExit(main())
