#!/usr/bin/env python3
"""Align FontB by zero padding TALK00 after its terminal, without changing any record offsets.
RC08 diagnostic; input/output hashes recorded by the caller. Does not publish game assets.
"""
import argparse,pathlib,struct,hashlib,shutil,subprocess,sys,tempfile,json
P=pathlib.Path
HERE=P(__file__).resolve().parent
RH=HERE.parent
sys.path[:0]=[str(RH/'start_jp'),str(RH/'v93_s01')]
import start_jp_tool as st,apply_system as ds
sha=lambda x:hashlib.sha256(x).hexdigest()
def fsha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build(src,out):
 assert fsha(src)=='ad0be012a3a376df0287f921c3e42786351848e73ff34c1625edf714af915711' and not out.exists()
 with src.open('rb') as f:f.seek(52920);z=struct.unpack('<I',f.read(4))[0];f.seek(511639552);cs=f.read(z)
 assert sha(cs)=='b69543f31ac94f877a544f899b9cc18137e4d6dc3a52e2a4f00824ca16525df2'
 raw=st.decode(cs);a=st.assets(raw);ix=st.index(raw);t=a['talk00.dat'];pad=(-ix['fontB.fnt'][0])%16
 assert pad==3 and t.endswith(bytes.fromhex('09ce050bbe4f02ff0b0000000000'))
 new=ds.rebuild(raw,{'talk00.dat':t+bytes(pad)});ni=st.index(new);b=st.assets(new)
 assert b['talk00.dat'][:len(t)]==t and all(b[n]==v for n,v in a.items() if n!='talk00.dat')
 assert all(ni[n][0]%16==0 for n in ['fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp'])
 with tempfile.TemporaryDirectory() as td:
  exe=P(td)/'compress';subprocess.run(['g++','-O3','-std=c++17',str(RH/'v93_u03/compress_opt.cpp'),'-o',str(exe)],check=True);enc=ds.encode(cs,new,exe)
 assert len(enc)<=5012594 and st.decode(enc)==new
 shutil.copyfile(src,out)
 with out.open('r+b') as f:f.seek(511639552);f.write(enc);f.write(bytes(5012594-len(enc)));f.seek(52920);f.write(struct.pack('<I',len(enc))+struct.pack('>I',len(enc)))
 return dict(iso_sha256=fsha(out),start_sha256=sha(enc),start_decoded_sha256=sha(new),talk_padding=pad,old_font_offset=ix['fontB.fnt'][0],new_font_offset=ni['fontB.fnt'][0],unchanged_non_talk_members=len(a)-1,release_allowed=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('src',type=P);p.add_argument('out',type=P);a=p.parse_args();print(json.dumps(build(a.src,a.out),indent=2))
