#!/usr/bin/env python3
"""RC11B: propagate exact native menu aliases into RC08 DLC, align FontB, preserve prior records."""
import argparse, json, pathlib, struct, subprocess, tempfile, sys
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path.insert(0,str(P(__file__).resolve().parent))
import install_choices as c
ac=c.ac;st=c.st;ds=c.ds;need=c.need
VARIANTS=[
(0,5,"552c7bc8bd997c7bc2da9a08e2077800659ff76ac330ecf05d0a114db34a9fd4"),
(5,9,"18c1150b9f4daacf91eb8b89bfc96cdfe6b43c922b5e107c645fb1788e67b20e"),
(9,13,"6b535d411c3eedc27b0bcd1e21ff26278a9ebc734d2010840b1560a88172d478"),
(13,17,"a9171f15594d7403b3e84ea2c769349ab371f0336851e6a3e79ff11660a18b47"),
(17,18,"915b50223ab9abb0eb63065e56bb1a419129abee62d5e936df394702796b3dd1")]
FONT=('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp')
def build(original,prior,src,out):
    need(not out.exists(),"new output directory")
    orig,cur,changes,report=c.prepare(original,prior)
    rr=ac.records(orig['talk00.dat'])
    aliases={rr[i][2]:new for i,new in changes['talk00.dat'].items()}
    need(len(aliases)==2,"base TALK00 aliases")
    pb=(src/'PARAM.PBP').read_bytes();need(ac.sha(pb)==ds.PBP_SHA,"PBP")
    out.mkdir();q=[]
    try:
        (out/'PARAM.PBP').write_bytes(pb)
        with tempfile.TemporaryDirectory() as td:
            exe=P(td)/'compress'
            subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
            for lo,hi,h in VARIANTS:
                ed=(src/f'DL_JP_{lo:02d}.EDAT').read_bytes()
                need(ac.sha(ed)==h and all((src/f'DL_JP_{i:02d}.EDAT').read_bytes()==ed for i in range(lo,hi)),"EDAT source")
                s=st.get(ed);raw=st.decode(s);a=st.assets(raw);ix=st.index(raw);t=a['talk00.dat'];rows=ac.records(t)
                hit={i:aliases[b] for i,(ev,o,b) in enumerate(rows) if b in aliases}
                need(list(hit)==[1316,1317] and [rows[i][0] for i in hit]==[3037004,3038001],"DLC identity")
                need(t.endswith(b'\0'*5),"original padding")
                new=c.compact.fixed_member(t,hit,[],len(t)+4096)
                pad=(-(ix[FONT[0]][0]+len(new)-len(t)))%16
                decoded=ds.rebuild(raw,{'talk00.dat':new+bytes(pad)})
                aa=st.assets(decoded);ni=st.index(decoded)
                need(all(ni[n][0]%16==0 for n in FONT),"FontB alignment")
                need(all(aa[n]==a[n] for n in a if n!='talk00.dat'),"non-TALK assets")
                after=ac.records(aa['talk00.dat']);need(len(rows)==len(after)==1965,"record inventory")
                for i,((ev,o,b),(v,oo,bb)) in enumerate(zip(rows,after)):
                    need(ev==v and bb==(hit[i] if i in hit else b+bytes(pad) if i==len(rows)-1 else b),"prior DLC record changed")
                cs=ds.encode(s,decoded,exe);need(st.decode(cs)==decoded,"LZS roundtrip")
                dst=st.replace_start(ed,cs);need(st.replace_start(dst,s)==ed,"EDAT reverse")
                for i in range(lo,hi):
                    (out/f'DL_JP_{i:02d}.EDAT').write_bytes(dst)
                result=dict(range=[lo,hi],edat_sha256=ac.sha(dst),start_sha256=ac.sha(cs),decoded_sha256=ac.sha(decoded),menu_aliases=2,unchanged_records=1962,padding=pad,old_font_offset=ix[FONT[0]][0],new_font_offset=ni[FONT[0]][0])
                q.append(result);print(json.dumps(result),flush=True)
        return dict(variants=q,edats=18,base_key_aliases=2,prior_dlc_master_keys_preserved=26,new_dlc_master_keys=0,runtime_certified=False,release_allowed=False)
    except BaseException:
        import shutil
        shutil.rmtree(out);raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('original','prior','source','output'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();print(json.dumps(build(a.original,a.prior,a.source,a.output),indent=2))
