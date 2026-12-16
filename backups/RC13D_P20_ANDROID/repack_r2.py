#!/usr/bin/env python3
"""R2 repack of Android P20 FULL, using JDK jarsigner plus existing v2 generator."""
import argparse, pathlib, runpy, struct, tempfile, subprocess, zipfile
from cryptography import x509
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import pkcs12
def aligned(z,name,data,alignment):
    zi=zipfile.ZipInfo(name);zi.compress_type=zipfile.ZIP_STORED
    off=z.fp.tell()+30+len(name.encode())
    pad=(-off-4)%alignment
    zi.extra=struct.pack("<HH",0xd935,pad)+bytes(pad)
    z.writestr(zi,data)
def main():
    ap=argparse.ArgumentParser()
    for n in ("generator_r1","engine","key","cert","output"):ap.add_argument(n,type=pathlib.Path)
    a=ap.parse_args()
    if a.output.exists():raise ValueError("new output required")
    s=a.generator_r1.read_text().replace("org/disgaea2/patcher/MainActivity","org/disgaea2/patcher/r2/MainActivity").replace("org.disgaea2.patcher.MainActivity","org.disgaea2.patcher.r2.MainActivity").replace('"org.disgaea2.patcher"','"org.disgaea2.patcher.r2"').replace('20.1"','20.2"').replace('("versionCode",21)','("versionCode",22)').replace('Disgaea 2 P20 FULL","20.2"','Disgaea 2 P20 FULL R2","20.2"').replace('("label","Disgaea 2 P20 FULL")','("label","Disgaea 2 P20 FULL R2")')
    s=s.replace('call(a,"v",A,"getWindow","Landroid/view/Window;",[],[14],0);a.const(1,128);call(a,"v","Landroid/view/Window;","addFlags","V",["I"],[0,1]);','')
    ns={"__name__":"r2"};exec(compile(s,"build_apk_r2.py","exec"),ns)
    key=serialization.load_pem_private_key(a.key.read_bytes(),None)
    cert=x509.load_der_x509_certificate(a.cert.read_bytes())
    with tempfile.TemporaryDirectory() as td:
        p=pathlib.Path(td);unsigned=p/"unsigned.apk";v1=p/"v1.apk";v1a=p/"v1_aligned.apk"
        with zipfile.ZipFile(unsigned,"w") as z:
            aligned(z,"AndroidManifest.xml",ns["make_manifest"](),4)
            aligned(z,"classes.dex",ns["make_dex"](),4)
            aligned(z,"lib/arm64-v8a/libpatch.so",a.engine.read_bytes(),4096)
        ks=p/"key.p12";pw=b"local-build-temporary"
        ks.write_bytes(pkcs12.serialize_key_and_certificates(b"patcher",key,cert,None,serialization.BestAvailableEncryption(pw)))
        ks.chmod(0o600)
        subprocess.run(["jarsigner","-keystore",str(ks),"-storetype","PKCS12","-storepass",pw.decode(),"-sigalg","SHA256withRSA","-digestalg","SHA-256","-signedjar",str(v1),str(unsigned),"patcher"],check=True)
        with zipfile.ZipFile(v1) as src,zipfile.ZipFile(v1a,"w") as dst:
            for i in src.infolist():
                data=src.read(i)
                if i.filename.startswith("META-INF/"):dst.writestr(i.filename,data,compress_type=zipfile.ZIP_DEFLATED)
                else:aligned(dst,i.filename,data,4096 if i.filename.endswith(".so") else 4)
        a.output.write_bytes(ns["sign_v2"](v1a.read_bytes(),key,cert))
    subprocess.run(["jarsigner","-verify",str(a.output)],check=True)
if __name__=="__main__":main()
