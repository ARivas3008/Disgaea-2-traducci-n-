#!/usr/bin/env python3
"""A09AJ: fix zombie class preview by shortening only its third help line.
Requires the authenticated A09AI cumulative delta and original JP ISO.
No game assets are included in this script. All original deltas are retained.
"""
import hashlib, json, mmap, pathlib, sys
SOURCE_SHA = "afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
BASE_DELTA_SHA = "8fc873c3c0ae24bcc0a6cc1b52af6fa5a54ad741d60e23d7ce9dc9771a7e9919"
BASE_ISO_SHA = "79501491fcac1e9557bbdd28f6ded93d037d26ef70b055be992cf209df7b98fa"
OLD = b"Se recupera por completo al derrotar a un rival con ataque normal."
NEW = b"Se recupera por completo al vencer con un ataque normal."
EBOOT_FILE_OFFSET = 0x192170
EBOOT_ISO_OFFSET = 0x33341800
def sha(data): return hashlib.sha256(data).hexdigest()
def varint(b,p):
    n=0
    while True:
        x=b[p];p+=1;n=(n<<7)|(x&127)
        if not x&128:return n,p
def windows(d):
    assert d[:5]==bytes.fromhex("d6c3c40000")
    p=5;t=0
    while p<len(d):
        kind=d[p];p+=1
        assert kind in (0,1)
        if kind: source_len,p=varint(d,p);source_start,p=varint(d,p)
        else: source_len=source_start=0
        size,p=varint(d,p);end=p+size
        target_len,p=varint(d,p)
        assert d[p]==0;p+=1
        data_len,p=varint(d,p);inst_len,p=varint(d,p);addr_len,p=varint(d,p)
        data_start=p;ins=p+data_len;addr=ins+inst_len
        assert addr+addr_len==end
        data_pos=data_start; ip=ins;ap=addr;start=t
        spans=[]
        while ip<addr:
            op=d[ip];ip+=1
            assert op in (1,19),hex(op)
            length,ip=varint(d,ip)
            if op==1:
                spans.append((t,length,data_pos,None))
                data_pos+=length
            else:
                off,ap=varint(d,ap)
                assert kind and off+length<=source_len
                spans.append((t,length,None,source_start+off))
            t+=length
        assert data_pos==ins and ip==addr and ap==end and t-start==target_len
        yield spans
        p=end
    assert p==len(d)
def main(source,base,output,iso_output=None):
    source=pathlib.Path(source);base=pathlib.Path(base);output=pathlib.Path(output)
    d=base.read_bytes();assert sha(d)==BASE_DELTA_SHA
    assert d.count(OLD)==1
    bp=d.index(OLD)
    assert d[bp+len(OLD)]==0
    fixed=d[:bp]+NEW.ljust(len(OLD),b"\0")+d[bp+len(OLD):]
    assert len(fixed)==len(d) and len(NEW)==56 and len(OLD)==66
    assert list(windows(d))==list(windows(fixed))
    h0=hashlib.sha256();h1=hashlib.sha256();found=False;total=0
    with source.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as src:
        assert sha(src)==SOURCE_SHA
        dest=open(iso_output,"wb") if iso_output else None
        try:
            for win in windows(d):
                for t,n,p,s in win:
                    prev=d[p:p+n] if p is not None else src[s:s+n]
                    new=fixed[p:p+n] if p is not None else prev
                    if prev!=new:
                        assert not found and p<=bp and bp+len(OLD)<=p+n
                        assert t+bp-p==EBOOT_ISO_OFFSET+EBOOT_FILE_OFFSET
                        assert prev[:bp-p]==new[:bp-p] and prev[bp-p+len(OLD):]==new[bp-p+len(OLD):]
                        found=True
                    h0.update(prev);h1.update(new);total+=n
                    if dest:dest.write(new)
        finally:
            if dest:dest.close()
    assert found and h0.hexdigest()==BASE_ISO_SHA
    output.write_bytes(fixed)
    qa={"version":"A09AJ","base":"A09AI","source_sha256":SOURCE_SHA,"base_patch_sha256":BASE_DELTA_SHA,
        "base_iso_sha256":h0.hexdigest(),"target_iso_sha256":h1.hexdigest(),"patch_sha256":sha(fixed),
        "patch_bytes":len(fixed),"iso_bytes":total,"modified_iso_offset":hex(EBOOT_ISO_OFFSET+EBOOT_FILE_OFFSET),
        "original_line_bytes":len(OLD),"corrected_line_bytes":len(NEW),"single_text_slot_changed":True,
        "other_iso_bytes_unchanged":True,"patch_format":"VCDIFF ADD/COPY all windows validated",
        "runtime_test":"PPSSPP 1.20.4; recovered normal save; A09AI missing sprite, JP visible; changing only third line in A09AI same-state test restores sprite and neighboring characters. Final ISO byte-equivalence checked; final cold-boot not repeated."}
    output.with_suffix(".qa.json").write_text(json.dumps(qa,indent=2)+"\n")
    print(json.dumps(qa,indent=2))
if __name__=="__main__":main(*sys.argv[1:])
