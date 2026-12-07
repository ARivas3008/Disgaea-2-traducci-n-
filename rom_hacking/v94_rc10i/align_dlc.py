#!/usr/bin/env python3
"""RC10I: align FontB of the exact five RC08 DLC variants without changing records."""
import argparse, hashlib, json, pathlib, shutil, struct, subprocess, sys, tempfile
P=pathlib.Path
RH=P(__file__).resolve().parent.parent
sys.path[:0]=[str(RH/'start_jp'),str(RH/'v93_s01')]
import start_jp_tool as st
import apply_system as ds
VARIANTS=[
(0,5,"552c7bc8bd997c7bc2da9a08e2077800659ff76ac330ecf05d0a114db34a9fd4"),
(5,9,"18c1150b9f4daacf91eb8b89bfc96cdfe6b43c922b5e107c645fb1788e67b20e"),
(9,13,"6b535d411c3eedc27b0bcd1e21ff26278a9ebc734d2010840b1560a88172d478"),
(13,17,"a9171f15594d7403b3e84ea2c769349ab371f0336851e6a3e79ff11660a18b47"),
(17,18,"915b50223ab9abb0eb63065e56bb1a419129abee62d5e936df394702796b3dd1")]
FONT=('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp')
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def build(src,out,report):
    need(not out.exists() and not report.exists(),"new outputs required")
    pb=(src/'PARAM.PBP').read_bytes()
    need(sha(pb)==ds.PBP_SHA,"PBP pin")
    originals=[]
    for lo,hi,digest in VARIANTS:
        ed=(src/f'DL_JP_{lo:02d}.EDAT').read_bytes()
        need(sha(ed)==digest and all((src/f'DL_JP_{i:02d}.EDAT').read_bytes()==ed for i in range(lo,hi)),"DLC pin")
        originals.append((lo,hi,ed))
    out.mkdir()
    try:
        (out/'PARAM.PBP').write_bytes(pb)
        qa=[]
        with tempfile.TemporaryDirectory() as tmp:
            exe=P(tmp)/'compress'
            subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True)
            for lo,hi,ed in originals:
                s=st.get(ed);raw=st.decode(s);ix=st.index(raw);a=st.assets(raw)
                t=a['talk00.dat'];pad=(-ix[FONT[0]][0])%16
                need(pad==6 and all(ix[n][0]%16==10 for n in FONT),"source alignment")
                need(t.rstrip(b'\0').endswith(bytes.fromhex('09be050bae4f02ff0b')) and t.endswith(b'\0'*5),"final terminal and padding")
                new=ds.rebuild(raw,{'talk00.dat':t+bytes(pad)});b=st.assets(new);ni=st.index(new)
                need(list(a)==list(b) and b['talk00.dat']==t+bytes(pad) and all(b[n]==a[n] for n in a if n!='talk00.dat'),"asset preservation")
                need(all(ni[n][0]%16==0 for n in FONT),"FontB alignment")
                # All record offsets/descriptors and payload bytes are unchanged.
                n,m=struct.unpack_from('<II',t);base=8+32*n
                need(n==m and n==1965 and b['talk00.dat'][:base]==t[:base],"TALK topology")
                cs=ds.encode(s,new,exe);need(st.decode(cs)==new,"LZS roundtrip")
                dest=st.replace_start(ed,cs)
                need(st.replace_start(dest,s)==ed,"EDAT reverse")
                for i in range(lo,hi):
                    f=out/f'DL_JP_{i:02d}.EDAT';f.write_bytes(dest)
                    need(f.read_bytes()==dest,"EDAT readback")
                row=dict(first=lo,last_exclusive=hi,source_sha256=sha(ed),edat_sha256=sha(dest),start_sha256=sha(cs),decoded_sha256=sha(new),talk_records=n,added_padding=pad,unchanged_other_members=len(a)-1,old_font_offset=ix[FONT[0]][0],new_font_offset=ni[FONT[0]][0],reverse_verified=True)
                qa.append(row);print(json.dumps(row),flush=True)
        q=dict(variants=qa,edats=18,param_pbp_sha256=sha(pb),runtime_certified=False,release_allowed=False)
        with report.open('x') as f:json.dump(q,f,indent=2)
        return q
    except BaseException:
        shutil.rmtree(out);raise
if __name__=='__main__':
    need(__debug__,"do not use -O")
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','output','report'):p.add_argument(n,type=P)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();print(json.dumps(build(a.source,a.output,a.report),indent=2))
