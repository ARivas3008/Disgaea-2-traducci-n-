#!/usr/bin/env python3
"""Local resource reconstruction only. Does not produce a cumulative ISO."""
import argparse,json,pathlib,subprocess,tempfile,sys
import dynamic_probe as d
P=pathlib.Path; need=d.need

def test(iso):
    report,plans,orig=d.audit(iso);changes=plans['medium'];need(len(changes)==73,'dynamic coverage')
    s=d.prev.c.read(iso,511639552,5012594);raw=d.prev.st.decode(s);assets=d.prev.st.assets(raw);ix=d.prev.st.index(raw);old=assets['talk00.dat']
    res,_,_=d.prev.c.ch.fo.font(s)
    new=d.prev.c.compact.fixed_member(old,changes,[],len(old)+sum(max(0,len(v)-len(d.ac.records(old)[i][2])) for i,v in changes.items()))
    pad=(-(ix['fontB.fnt'][0]+len(new)-len(old)))%16
    expected={**assets,**res,'talk00.dat':new+bytes(pad)}
    decoded=d.prev.ds.rebuild(raw,{**res,'talk00.dat':new+bytes(pad)})
    need(d.prev.st.assets(decoded)==expected,'asset roundtrip');ni=d.prev.st.index(decoded)
    need(all(ni[n][0]%16==0 for n in d.prev.FONT),'FontB alignment')
    rr=d.ac.records(old);nr=d.ac.records(expected['talk00.dat']);need(len(rr)==len(nr),'record count')
    for i,((ev,o,b),(ev2,o2,b2)) in enumerate(zip(rr,nr)):
        need(ev==ev2 and b2==changes.get(i,b)+(bytes(pad) if i==len(rr)-1 else b''),'record readback')
    with tempfile.TemporaryDirectory() as tmp:
        exe=P(tmp)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(d.RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
        cs=d.prev.ds.encode(s,decoded,exe);need(d.prev.st.decode(cs)==decoded,'compressed readback')
    return dict(profile='medium',changed_records=len(changes),untouched_records=len(rr)-len(changes),record_count=len(rr),source_talk_bytes=len(old),target_talk_bytes=len(expected['talk00.dat']),alignment_pad=pad,source_start_bytes=len(s),target_start_bytes=len(cs),source_start_sha256=d.ac.sha(s),target_start_sha256=d.ac.sha(cs),target_talk_sha256=d.ac.sha(expected['talk00.dat']),target_decoded_sha256=d.ac.sha(decoded),fits_original_compressed_extent=len(cs)<=len(s),assets=len(assets),other_original_assets_preserved=len(assets)-len(res)-1,corrected_font_assets=len(res),font_aligned=True,roundtrip=True,installed=0,runtime_certified=False,release_allowed=False)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('iso',type=P);p.add_argument('report',type=P);a=p.parse_args();q=test(a.iso)
    with a.report.open('x',encoding='utf-8') as f:json.dump(q,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps(q,indent=2))
