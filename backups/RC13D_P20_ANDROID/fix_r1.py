#!/usr/bin/env python3
"""Correct original P20 Android APK generator, producing build_apk_r1.py."""
import argparse, hashlib, pathlib
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    assert not a.output.exists()
    raw=a.original.read_bytes()
    assert sha(raw)=="dd56b85198a5df1a7c6bc0d9a0a8ac430829d14e1051d7b2ac4e0e60fd3e6d50"
    s=raw.decode()
    s=s.replace('buf=bytearray(U16(self.regs,self.ins,8,1 if self.try_ else 0)+U32(0,len(words))+U16(*words))',
'''outs=max((len(v[2]) for kind,v in self.items if kind in ("call","range")),default=0)
        assert outs<=5 or outs<=self.regs
        buf=bytearray(U16(self.regs,self.ins,outs,1 if self.try_ else 0)+U32(0,len(words))+U16(*words))''')
    s=s.replace('"20.0","org.disgaea2.patcher.MainActivity"','"20.1","org.disgaea2.patcher.MainActivity"').replace('("versionCode",20),("versionName","20.0")','("versionCode",21),("versionName","20.1")')
    s=s.replace('p.add_argument("--key",type=pathlib.Path,required=True);a=p.parse_args()','p.add_argument("--key",type=pathlib.Path,required=True);p.add_argument("--cert",type=pathlib.Path,help="Existing DER certificate for in-place updates");a=p.parse_args()')
    s=s.replace('    import io\n    b=io.BytesIO()', '''    if a.cert:
        cert=x509.load_der_x509_certificate(a.cert.read_bytes())
        assert cert.public_key().public_numbers()==key.public_key().public_numbers()
    import io
    b=io.BytesIO()''')
    s=s.replace('m=self.d.meth(c,n,r,ps);op=', '''assert len(rr)==sum(2 if t in ("J","D") else 1 for t in ps)+(kind!="s"), (c,n,rr,ps)
        assert all(0<=i<self.regs for i in rr)
        m=self.d.meth(c,n,r,ps);op=''')
    b=s.encode()
    assert sha(b)=="9307ca0cd5a1764afcb5b42e7c275c463402399b74ff715a37f8330916b64683"
    a.output.write_bytes(b)
if __name__=="__main__":main()
