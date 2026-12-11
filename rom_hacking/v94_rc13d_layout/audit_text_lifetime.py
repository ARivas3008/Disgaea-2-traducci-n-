#!/usr/bin/env python3
"""Read-only RC13D-P07 audit. No ROM data emitted. Python standard library only."""
import argparse, hashlib, json, re, struct
from pathlib import Path
ISO="3f0615a28386c9294805eec78f4bf6fb0c9884f6a0aad4057c35a79283c1955e"
ELF="339c6f99f38c5d66c0b33b67f2645e530add594f2b6e7889aab064e63fcc17f1"
STATE=0x08d3fbe0
SCRATCH=0x08d3ff00
SITES=(0x0888f204,0x08890f5c,0x08891234,0x08891320,0x088914b8,0x0889172c,0x0889176c,0x0889108c,0x0889143c,0x088923bc)
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def u(b,o):return struct.unpack_from("<I",b,o)[0]
def decode(s):
    need(s[:4]==b"dat\0" and u(s,8)==len(s)-4,"LZS header")
    marker=s[12];o=bytearray();i=16
    while i<len(s):
        b=s[i];i+=1
        if b!=marker:o.append(b);continue
        d=s[i];i+=1
        if d==marker:o.append(marker);continue
        l=s[i];i+=1;d-=d>marker
        need(0<d<=len(o) and l>0,"LZS backref")
        o.extend((o[-d:]*((l+d-1)//d))[:l])
    need(len(o)==u(s,4),"LZS size");return bytes(o)
def start(s):
    b=decode(s);n=u(b,0);base=16+32*n;pos=base;o={}
    for i in range(n):
        e,name=struct.unpack_from("<I28s",b,16+32*i);e+=base
        name=name.split(b"\0")[0].decode("ascii")
        need(pos<=e<=len(b) and name not in o,"START directory")
        o[name]=b[pos:e];pos=e
    need(pos==len(b),"START size");return o
def nis(b):
    need(b[:8]==b"NISPACK\0","NISPACK");o={}
    n=u(b,12)
    for h in range(16,16+44*n,44):
        name=b[h:h+32].split(b"\0")[0].decode("ascii")
        p,s=struct.unpack_from("<II",b,h+32)
        need(16+44*n<=p<=p+s<=len(b) and name not in o,"NISPACK directory")
        o[name]=b[p:p+s]
    return o
def audit_refs(members,n):
    count=0;ids=set();maxrun=0;hits=[]
    for name,b in members.items():
        positions=list(re.finditer(b"\x01\x7f\x1a",b))
        last=-1;run=0
        for m in positions:
            p=m.start();v=b[p+3:p+6]
            need(len(v)==3 and all(32<=x<=126 for x in v) and b[p+6:p+7]==b"\0",f"malformed reference {name}:{p:x}")
            i=((v[0]-32)*95+v[1]-32)*95+v[2]-32
            need(i<n,f"reference out of range {name}:{p:x}")
            count+=1;ids.add(i);run=run+1 if p==last+7 else 1;last=p
            maxrun=max(maxrun,run)
            if i==4106:hits.append([name,p])
    return {"references":count,"unique_ids":len(ids),"max_adjacent_tokens":maxrun,"paliza_row_4106_locations":hits}
def make_reader(elf):
    ph=u(elf,28);segs=[struct.unpack_from("<8I",elf,ph+i*32) for i in range(struct.unpack_from("<H",elf,44)[0])]
    def read(a):
        for t,o,v,p,fs,ms,fl,al in segs:
            if t==1 and v<=a<=v+fs-4:return u(elf,o+a-v)
        raise ValueError(f"unmapped {a:x}")
    def read_bytes(a,n):
        for t,o,v,p,fs,ms,fl,al in segs:
            if t==1 and v<=a<=v+fs-n:return elf[o+a-v:o+a-v+n]
        raise ValueError("unmapped")
    return read,read_bytes
def exec_slice(read,pc,stop,mem,registers):
    """Execute the actual selection / normal-termination MIPS slices.
    Stop before calling I/O or the original parser. Synthetic memory only."""
    r=[0]*32
    for k,v in registers.items():r[k]=v
    def simple(w):
        op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31
        imm=w&65535;si=imm if imm<32768 else imm-65536
        if w==0:return
        if op==15:r[rt]=imm<<16
        elif op==13:r[rt]=r[rs]|imm
        elif op==9:r[rt]=(r[rs]+si)&0xffffffff
        elif op==35:r[rt]=mem.get((r[rs]+si)&0xffffffff,0)
        elif op==43:mem[(r[rs]+si)&0xffffffff]=r[rt]
        elif op==0 and w&63==33:r[rd]=(r[rs]+r[rt])&0xffffffff
        else:raise ValueError(f"unsupported {w:08x}")
        r[0]=0
    for _ in range(512):
        if pc in stop:return pc,r
        w=read(pc);op=w>>26;rs=w>>21&31;rt=w>>16&31
        imm=w&65535;si=imm if imm<32768 else imm-65536
        if op in (2,4,5):
            if op==2:target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
            else:target=pc+4+4*si if (r[rs]==r[rt])==(op==4) else pc+8
            simple(read(pc+4));pc=target
        else:simple(w);pc+=4
    raise ValueError("slice did not terminate")
def lifetime_tests(read):
    # s2=context, a1=cursor, v1=context+0x20000 (native sw -0x2d50).
    normal=0x08d3f9c8;io=0x08d3fca0;ctx=0x09010000;end=SCRATCH+28
    mem={}
    def select(c):return exec_slice(read,0x08d3fa90,{normal,io},mem,{18:c})
    def finish(c,p):return exec_slice(read,0x08d3fb04,{normal},mem,{18:c,5:p,3:c+0x20000})
    pc,r=select(ctx);need(pc==io and r[9]==STATE,"free slot")
    mem.update({STATE:ctx,STATE+4:0x09120000,STATE+8:end})
    finish(ctx,end-1);need(mem[STATE]==ctx,"wrong end releases")
    finish(ctx+4,end);need(mem[STATE]==ctx,"wrong owner releases")
    finish(ctx,end);need(mem[STATE]==0 and mem[ctx+0x1d2b0]==0x09120000,"normal release")
    # Simulate cancellations bypassing the final-NUL path: P04 stubs only clear rows.
    for i in range(16):
        c=ctx+0x1000*i
        pc,r=select(c);need(pc==io and r[9]==STATE+12*i,"allocation")
        mem[STATE+12*i]=c;mem[STATE+12*i+4]=0x09120000+i*8;mem[STATE+12*i+8]=SCRATCH+128*i+28
    pc,r=select(ctx+0x20000);need(pc==normal,"full table fallback")
    pc,r=select(ctx);need(pc==io and r[9]==STATE,"address reuse")
    # Proposed lifecycle contract, not installed MIPS: reset only closed owner.
    # Require a new authoritative script cursor, not a pointer into scratch.
    def retire(c,new_cursor):
        need(not SCRATCH<=new_cursor<SCRATCH+16*128,"new cursor aliases scratch")
        mem[c+0x1d2b0]=new_cursor
        for i in range(16):
            p=STATE+12*i
            if mem.get(p)==c:
                for j in (0,4,8):mem[p+j]=0
    others={p:mem[p] for p in range(STATE+12,STATE+192,4)}
    retire(ctx,0x09130000)
    need(all(mem[p]==v for p,v in others.items()),"other owners changed")
    need(select(ctx+0x20000)[1][9]==STATE,"released slot not reusable")
    try:retire(ctx,SCRATCH+1)
    except ValueError:pass
    else:raise ValueError("scratch cursor accepted")
    return {"native_normal_release":True,"native_wrong_owner_or_end_retained":True,
            "synthetic_16_abandoned_slots_exhaust_pool":True,"native_reuse_same_context_address":True,
            "proposed_owner_only_reset_model":True,"proposed_reject_scratch_cursor":True}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("iso",type=Path);p.add_argument("--dlc",type=Path)
    p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    need(not a.report.exists(),"new report required")
    with a.iso.open("rb") as f:need(hashlib.file_digest(f,"sha256").hexdigest()==ISO,"exact P07 ISO required")
    with a.iso.open("rb") as f:
        def at(o,n):f.seek(o);b=f.read(n);need(len(b)==n,"short read");return b
        elf=at(859052032,3713152)
        pack=nis(at(508264448,3362798))
        pack["talk00.dat"]=start(at(511639552,4954660))["talk00.dat"]
    need(sha(elf)==ELF,"EBOOT")
    read,rb=make_reader(elf)
    n=u(elf,1611756)&65535;base=((u(elf,1612508)&65535)<<16)|(u(elf,1612512)&65535)
    need((n,base)==(10529,0x241800),"bank geometry")
    table=rb(0x08d3fb54,128);widths=[]
    for i in range(n):
        row=elf[base+i*128:base+(i+1)*128]
        need(row[:3]==b"\x01\x7f\x1d","bank marker")
        end=row.index(0,3);need(not any(row[end:]),"nonzero row padding")
        j=3;expanded=0
        while j<end:
            c=row[j]
            if c==0xf0:need(j+1<end,"split multibyte character");j+=2
            else:need(32<=c<=126 and table[c],"unsupported ASCII");j+=1
            expanded+=2
        need(expanded+1<=112,"native row capacity");widths.append(expanded)
    # Confirm every P04 stub writes only the three first-byte positions,
    # not the bank-owner table. This is not proof of the visual symptom.
    for s in SITES:
        w=read(s);need(w>>26==2,"reset jump")
        dst=((s+4)&0xf0000000)|((w&0x3ffffff)<<2)
        seq=[read(dst+4*i) for i in range(6)]
        need(all((x>>26)==40 and ((x>>16)&31)==0 for x in seq[1:4]) and [x&65535 for x in seq[1:4]]==[0x3874,0x38e4,0x3954],"reset rows")
        need(seq[4]>>26==2 and seq[5]==0,"reset return")
    result={"iso_sha256":ISO,"elf_sha256":ELF,"narrative_rows":n,"max_expanded_bytes":max(widths),"native_row_capacity":112,
            "base":audit_refs(pack,n),"reset_stubs_verified":len(SITES),"lifetime_slice_tests":lifetime_tests(read),
            "dlc":[],"runtime_certified":False,"patch_applied":False}
    if a.dlc:
        for i in range(18):
            b=(a.dlc/f"DL_JP_{i:02d}.EDAT").read_bytes()
            s=start(nis(b)["start_jp.lzs"])
            result["dlc"].append({"index":i,"sha256":sha(b),**audit_refs({k:v for k,v in s.items() if "talk" in k.lower() or "script" in k.lower()},n)})
    a.report.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
