#!/usr/bin/env python3
"""A08D: reproduce two-page item-description plan from authenticated A07 EBOOT and mitem.
Offline only. No native consumer modifications, no ISO writes.
"""
import argparse, hashlib, json, pathlib, re, runpy, struct
HERE=pathlib.Path(__file__).resolve().parent
def req(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def split(text,measure,limit=360):
    candidates=[]
    for m in re.finditer(b" ",text):
        x,y=text[:m.start()],text[m.end():]
        if not x or not y or x.endswith(b" ") or y.startswith(b" "):continue
        a,b=measure(x),measure(y)
        if max(a,b)<=limit:
            priority=0 if x.endswith((b".",b"!",b"?")) and min(a,b)>=120 else 1
            candidates.append(((priority,abs(a-b),-a),x,y,a,b))
    req(bool(candidates),"no valid two-page split")
    _,x,y,a,b=min(candidates)
    req(x+b" "+y==text,"editorial text changed")
    return x,y,a,b
def build(e,mitem):
    plan=json.loads((HERE/"item_pages_a08d_plan.json").read_text())
    req(sha(e)==plan["elf_sha256"] and sha(mitem)==plan["mitem_sha256"],"input hash")
    req(len(mitem)==72976 and struct.unpack_from("<II",mitem)==(608,608),"mitem inventory")
    A=runpy.run_path(str(HERE/"rebuild_a07.py"))
    phoff=struct.unpack_from("<I",e,28)[0]
    ph=[struct.unpack_from("<8I",e,phoff+i*32) for i in range(4)]
    measure=lambda b:A["measure"](e,ph,b)
    rows={};short=long=0
    for i in range(608):
        p=8+i*120
        field=mitem[p+21:p+80]
        req(b"\0" in field,"unterminated description")
        raw=field.split(b"\0",1)[0]
        m=re.fullmatch(rb"~@([0-9]{4})@~",raw)
        ident=int(m[1]) if m else None
        if m:
            req(ident<1665,"invalid marker")
            data=e[0x18f000+112*ident:0x18f000+112*(ident+1)]
            req(b"\0" in data,"unterminated bank record")
            text=data.split(b"\0",1)[0]
        else:text=raw
        if measure(text)<=420:
            short+=1;continue
        req(ident is not None,"unexpected direct long description")
        x,y,a,b=split(text,measure)
        row=[ident,len(x),a,b,len(text)]
        req(ident not in rows or rows[ident]==row,"shared marker conflict")
        rows[ident]=row;long+=1
    req((short,long,len(rows))==(497,111,98),"description inventory")
    req(sorted(rows.values())==plan["rows"],"plan mismatch")
    return plan
class PageState:
    """Model of P05 edge-event semantics. Not a native hook.
    Caller must prove the menu owns logical button 12 before consuming it.
    The selection identity includes menu instance and item/slot identity.
    """
    def __init__(self):self.key=None;self.page=0
    def update(self,key,has_second,button_state,owns_triangle):
        if key!=self.key or not has_second:
            self.key=key;self.page=0
            return self.page,False
        if has_second and owns_triangle and button_state==2:
            self.page^=1
            return self.page,True
        return self.page,False
    def close(self):self.key=None;self.page=0
def test_state():
    q=PageState()
    for i in range(608):
        key=("shop",i);q.close()
        assert q.update(key,True,0,True)==(0,False)
        assert q.update(key,True,2,False)==(0,False)
        assert q.update(key,True,2,True)==(1,True)
        assert q.update(key,True,1,True)==(1,False)
        assert q.update(key,True,2,True)==(0,True)
        assert q.update(key,False,2,True)==(0,False)
    return 608*6
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("elf",type=pathlib.Path);p.add_argument("mitem",type=pathlib.Path)
    a=p.parse_args();build(a.elf.read_bytes(),a.mitem.read_bytes())
    print("608 descriptions audited, 111 two-page records; state-model checks:",test_state())
