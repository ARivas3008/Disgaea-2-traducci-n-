#!/usr/bin/env python3
"""RC11A: static choice audit, never installs menus or certifies choice runtime."""
import argparse, collections, hashlib, json, pathlib, sys
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path[:0]=[str(RH/x) for x in ('v94_rc10g','v94_rc08','v94_canonical','v94_rc04','v94_rc05')]
import audit_coexistence as ac
import narrative_plan as np
import reconstruct_diagnostic as fo
import persistent_layout as pl
import extend_narrative as ex
KEYS=[('CM121', '112', 'talk01_jp.dat', '950', '0x2ED07'), ('CM122', '113', 'talk01_jp.dat', '953', '0x2FA47'), ('CM123', '114', 'talk01_jp.dat', '964', '0x30A7C'), ('CM124', '116', 'talk01_jp.dat', '967', '0x30EE8'), ('CMLOC', '2002456', 'talk01_jp.dat', '70', '0xA9BC'), ('PSP', '1726', 'talk17_jp.dat', '464', '0x1D57D'), ('EXTRA', '3037004', 'talk00.dat', '1360', '0x2B34F'), ('EXTRA', '3038001', 'talk00.dat', '1361', '0x2B3CD'), ('EXTRA', '2002023', 'talk01_jp.dat', '60', '0x8F03'), ('EXTRA', '2002491', 'talk01_jp.dat', '107', '0xC233'), ('EXTRA', '2002533', 'talk01_jp.dat', '123', '0xDD8B'), ('EXTRA', '2002073', 'talk01_jp.dat', '204', '0x10F5F'), ('EXTRA', '2002485', 'talk01_jp.dat', '210', '0x116BF'), ('EXTRA', '2002690', 'talk01_jp.dat', '256', '0x12612'), ('EXTRA', '2002691', 'talk01_jp.dat', '257', '0x1265F'), ('EXTRA', '2002692', 'talk01_jp.dat', '258', '0x126AC'), ('EXTRA', '2002693', 'talk01_jp.dat', '259', '0x126F9'), ('EXTRA', '2002694', 'talk01_jp.dat', '260', '0x12746'), ('EXTRA', '2002750', 'talk01_jp.dat', '273', '0x130B1'), ('EXTRA', '2002556', 'talk01_jp.dat', '275', '0x13531'), ('EXTRA', '2002800', 'talk01_jp.dat', '278', '0x13685'), ('EXTRA', '2002850', 'talk01_jp.dat', '859', '0x21FB3'), ('EXTRA', '2002711', 'talk01_jp.dat', '896', '0x24897'), ('EXTRA', '2002740', 'talk01_jp.dat', '913', '0x282F6'), ('EXTRA', '2003211', 'talk17_jp.dat', '158', '0x79B9'), ('EXTRA', '2003711', 'talk17_jp.dat', '406', '0x13429'), ('EXTRA', '2003871', 'talk17_jp.dat', '435', '0x18AC7')]
def audit(iso,aligned):
    if not __debug__:raise RuntimeError("do not use -O")
    assert ac.fsha(iso)==ac.ISO and ac.fsha(aligned)==ac.RC08
    master=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    entries=[(s['id'],e) for s in master['narrative']['sections'] for e in s['entries']]
    lookup={(s,*e[:4]):e for s,e in entries}
    talks,_,_=ac.unpack_talks(iso);c_talk,_,_=ac.unpack_talks(aligned)
    rr={n:ac.records(t) for n,t in talks.items()};cr={n:ac.records(t) for n,t in c_talk.items()}
    with iso.open('rb') as f:f.seek(511639552);origstart=f.read(5012594)
    res,_,_=fo.font(origstart);_,a2,e2=ex.font_extra(res)
    labels={l for _,e in entries for l in e[6].splitlines() if l.endswith('：')}
    freq=collections.Counter(m[1] for _,e in entries for l in e[7].strip().splitlines() if (m:=np.LABEL.match(l)))
    known={l for l,c in freq.items() if c>=2 and not any(x in l for x in '【】!?¿¡.«»…$＄§￥#') and len(l.split())<=12}
    report=[]
    for k in KEYS:
        e=lookup[k];v,o,b=rr[k[2]][int(k[3])]
        assert (v,o)==(int(k[1]),int(k[4],16))
        rows=np.native_rows(b);j=np.jp_turns(e[6],labels);es=np.es_turns(e[7],len(j),known)
        assert [x[2] for x in rows]==[l for _,ls in j for l in ls]
        marks=[i for i,(x,y) in enumerate(zip(rows,rows[1:])) if len(b[x[1]:y[0]])==2 and b[x[1]]==20];assert len(marks)==1
        ix=marks[0]+1;n=b[rows[ix-1][1]+1];assert n>=2 and ix+n==len(rows)
        assert all(b[x[1]:y[0]] in (b'',b'\x02') for x,y in zip(rows[:ix],rows[1:ix]))
        assert all(b[x[1]:y[0]].endswith(b'\x14') for x,y in zip(rows[ix:],rows[ix+1:]))
        txt=[l for _,ls in es for l in ls];assert len(txt)>n
        prompt=' '.join(txt[:-n]);opts=txt[-n:]
        assert not set(prompt+''.join(opts))&(np.CONTROLS|{'＠'})
        yesno=n==2 and [x[2] for x in rows[ix:]]==['はい','いいえ'] and opts==['Sí','No']
        assert yesno or all(x[2].startswith(('・','→','←')) and y.startswith(x[2][0]) for x,y in zip(rows[ix:],opts))
        pg=pl.paginate(prompt,340,101,a2,e2)
        assert len(pg)==1+sum(b[x[1]:y[0]]==b'\x02' for x,y in zip(rows[:ix],rows[1:ix]))
        pairs=[(rows[0][0],rows[ix-1][1],b'\x02'.join(b''.join(b'\x01'+e2(l)+b'\0' for l in page) for page in pg))]
        widths=[];bytesizes=[]
        for (s,z,_),txt in zip(rows[ix:],opts):
            enc=b''.join(c.encode('cp932') if c in '・→←' else e2(c) for c in txt)
            width=sum(15 if c in '・→←' else a2(c) for c in txt)
            assert len(enc)+1<=55 and width<=272
            widths.append(width);bytesizes.append(len(enc)+1);pairs.append((s,z,b'\x01'+enc+b'\0'))
        pos=0;new=bytearray();gaps=[]
        for s,z,v in pairs:
            assert pos<=s<z<len(b)
            gap=b[pos:s];new.extend(gap);new.extend(v);gaps.append(hashlib.sha256(gap).hexdigest());pos=z
        new.extend(b[pos:]);gaps.append(hashlib.sha256(b[pos:]).hexdigest())
        pos=outpos=0
        for s,z,v in pairs:
            assert new[outpos:outpos+s-pos]==b[pos:s]
            outpos+=s-pos+len(v);pos=z
        assert new[outpos:]==b[pos:]
        hits=[(name,i) for name,rs in rr.items() for i,(ev,o,t) in enumerate(rs) if t==b]
        assert all(cr[name][i][2]==b for name,i in hits)
        report.append(dict(key=list(k),record_sha256=ac.sha(b),options=n,kind='yes_no' if yesno else 'bullet',prompt_pages=len(pg),option_widths=widths,option_bytes=bytesizes,physical_copies=len(hits),opaque_gap_hashes=gaps,terminal=b[rows[-1][1]],simulated_sha256=ac.sha(new)))
    return dict(menus=len(report),options=sum(x['options'] for x in report),physical_copies=sum(x['physical_copies'] for x in report),kinds=dict(collections.Counter(x['kind'] for x in report)),max_width=max(max(x['option_widths']) for x in report),max_bytes=max(max(x['option_bytes']) for x in report),entries=report,installed=False,runtime_certified=False,release_allowed=False)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('original','aligned','report'):p.add_argument(n,type=P)
    a=p.parse_args();q=audit(a.original,a.aligned)
    with a.report.open('x') as f:json.dump(q,f,indent=2)
