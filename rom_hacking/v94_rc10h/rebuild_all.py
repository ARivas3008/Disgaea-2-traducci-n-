#!/usr/bin/env python3
"""RC10H: recover the historical RC08 and RC10F candidates and attempt RC10G.
Development only. All outputs are local; no original or patched binaries distributed.
"""
import argparse, hashlib, json, pathlib, shutil, struct, subprocess, sys, tempfile
P=pathlib.Path
HERE=P(__file__).resolve().parent
RH=HERE.parent
ROOT=RH.parent
ISO="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
ELF="630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77"
PBP="84f9786496dd920b45c68d8b09be96bfaa4886a768193ee38e6272319dbf60d6"
VARIANTS=[
(0,5,"fe96431e2881a3a3166163be46fc3977a78731814e441d775e07d7c2f7ed3aed","1eefba5adb682ec0b4422884c06130441e466bda4b3630739f666dddb1a15f51"),
(5,9,"3a43d79e4cc5d2db32f1282eb7c072a39bfd2f8c603b1f8b3a1fa7cd23b26c3d","d74b94213784ff2b8bbf4732cba2eb99900d4b5dd3e1b86de2d1b1c813217bf8"),
(9,13,"605abe5f19d02744ef2f17582e2e9009cc490afa513cb0bb9379de643e205fb8","517e472da19dd4a097582ca08975b13a07835dbbc874139a8b3e9fe80dfbb76e"),
(13,17,"c93c1b70f8615afccf51e83ea17d99ba4c9a2952986f75d21aae1b22e181e52f","14bdbd554182cf7253993ba64699f26cad234c8c597426d8fbc8f3eafe1fb1d5"),
(17,18,"c0fc7185c43fc1d7d307e4afe2f1b518ae95a2f4b5e21cd458b5950c6ec232b0","58979ccdfad35705ae9069de7b370286c47be018a095c7c8a0341be470666803")]
CHECKPOINTS={
"mass.iso":"5f7e536aede17171c2c72bf58977ca5619432c3075fd3bb2921c66329b88e643",
"extended/staging.iso":"20acd7f23d773c32614e3fab0e823acb0b917da33ba954dbbc471932a1cddaab",
"RC08_1035.iso":"ad0be012a3a376df0287f921c3e42786351848e73ff34c1625edf714af915711",
"RC08_aligned.iso":"203b3904094ccbf0a17aa540bce680c38bcbbcb43718d22e3042329c367d4f54",
"RC04_START.LZS":"1722392bb16759fc970ba82b80e3e6b4f0f318778841c6590451b27bc1894f99",
"RC10F.iso":"e39ccdf9ace2994f58dc01461f7d40a7aed03bed92a001a7dfe0bae25af99eb4"}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def check(p,h):
    need(p.is_file() and fsha(p)==h,"missing or unexpected SHA-256: "+str(p))
def embedded_start(b):
    need(len(b)>=16 and b[:8]==b"NISPACK\0","EDAT header")
    n=struct.unpack_from("<I",b,12)[0]
    need(16+44*n<=len(b),"EDAT directory bounds")
    hits=[]
    for j in range(n):
        name,o,z,_=struct.unpack_from("<32sIII",b,16+44*j)
        need(16+44*n<=o<=o+z<=len(b),"EDAT member bounds")
        if name.split(b"\0")[0].lower()==b"start_jp.lzs":hits.append(b[o:o+z])
    need(len(hits)==1,"unique START")
    return hits[0]
def verify_originals(iso,elf,dlc):
    check(iso,ISO);check(elf,ELF);check(dlc/"PARAM.PBP",PBP)
    need(elf.read_bytes()[:4]==b"\x7fELF","decrypted ELF")
    rows=[]
    for lo,hi,eh,sh in VARIANTS:
        for i in range(lo,hi):
            f=dlc/f"DL_JP_{i:02d}.EDAT";b=f.read_bytes()
            need(sha(b)==eh and sha(embedded_start(b))==sh,"DLC pin: "+f.name)
            rows.append(dict(file=f.name,sha256=eh,start_sha256=sh))
    return dict(original_iso=ISO,original_elf=ELF,param_pbp=PBP,dlc_files=rows,dlc_variants=5,release_allowed=False)
def verify_sources():
    q=json.loads((HERE/"SOURCE_LOCK.json").read_text());rows=q["files"]
    need(len(rows)==32,"unexpected source lock size")
    for n,x in rows.items():
        p=ROOT/n;need(p.is_file(),"missing source: "+n)
        b=p.read_bytes();h=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
        need(h==x["git_blob"] and len(b)==x["bytes"],"source lock mismatch: "+n)
    return len(rows)
def run(rel,*args):
    subprocess.run([sys.executable,str(RH/rel),*map(str,args)],cwd=ROOT,check=True)
def stage(work,name,action):
    p=work/name
    if not p.exists():
        print("Building "+name,flush=True);action()
    check(p,CHECKPOINTS[name])
    print("Verified "+name,flush=True)
def make_start(iso,out):
    sys.path.insert(0,str(RH/"v94_rc04"))
    import reconstruct_diagnostic as f
    with iso.open("rb") as g:g.seek(511639552);s=g.read(5012594)
    need(sha(s)=="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18","original START")
    res,_,_=f.font(s);raw=f.gf.lzs(s);ix=f.member_ranges(raw);fixed=bytearray(raw)
    for n,b in res.items():
        lo,hi=ix[n];need(hi-lo==len(b),"font member length");fixed[lo:hi]=b
    need(sha(fixed)=="2a28bec4aa43af44355e6f1a29c713dd85f3009893e2cae3d0f50778b22b3657","RC04 decoded START")
    with tempfile.TemporaryDirectory() as tmp:
        exe=P(tmp)/"compress"
        subprocess.run(["g++","-O3","-std=c++17",str(RH/"v93_u03/compress_opt.cpp"),"-o",str(exe)],check=True)
        marker=struct.unpack_from("<I",s,12)[0]
        tokens=subprocess.run([str(exe),str(marker)],input=bytes(fixed),stdout=subprocess.PIPE,check=True).stdout
    cs=b"dat\0"+struct.pack("<III",len(fixed),len(tokens)+12,marker)+tokens
    need(sha(cs)==CHECKPOINTS["RC04_START.LZS"] and f.gf.lzs(cs)==fixed,"RC04 compressed START")
    with out.open("xb") as g:g.write(cs)
def rebuild(iso,elf,dlc,work):
    verify_sources()
    need(shutil.which("g++") is not None,"g++ required for development build")
    import numpy
    need(not work.exists() or work.is_dir(),"work directory")
    work.mkdir(parents=True,exist_ok=True)
    # Stage files are never replaced. Reuse only exact historical hashes.
    mass=work/"mass.iso";qa=work/"mass_QA.json";ext=work/"extended";eq=work/"extended_QA.json"
    old=work/"RC08_1035.iso";aligned=work/"RC08_aligned.iso";start=work/"RC04_START.LZS";probe=work/"RC10F.iso"
    stage(work,"mass.iso",lambda:run("v94_canonical/build_mass_narrative.py",iso,elf,mass,qa,"--diagnostic"))
    q=json.loads(qa.read_text())
    need(q["iso_sha256"]==CHECKPOINTS["mass.iso"] and q["narrative_counts"]=={"inserted_static":910,"blocked":794},"mass QA")
    stage(work,"extended/staging.iso",lambda:run("v94_rc08/extend_narrative.py",iso,mass,qa,dlc,ext,eq,elf))
    q=json.loads(eq.read_text())
    need(q["iso_sha256"]==CHECKPOINTS["extended/staging.iso"] and q["bank_rows"]==3776 and q["added_base"]==99 and q["added_dlc"]==26,"extended QA")
    stage(work,"RC08_1035.iso",lambda:run("v94_rc08/disk_bank.py",ext/"staging.iso",old,"--qa",eq))
    stage(work,"RC08_aligned.iso",lambda:run("v94_rc08/align_start.py",old,aligned))
    stage(work,"RC04_START.LZS",lambda:make_start(iso,start))
    stage(work,"RC10F.iso",lambda:run("v94_rc10f/build_indexed_probe.py",iso,elf,start,probe,"--diagnostic"))
    final=work/"RC10H_combined_diagnostic.iso"
    run("v94_rc10g/audit_coexistence.py",iso,"--base",aligned,"--probe",probe,"--output",final,"--diagnostic")
    print(json.dumps(dict(combined_sha256=fsha(final),runtime_certified=False,release_allowed=False),indent=2))
def main():
    need(__debug__,"do not use Python -O")
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("iso","elf","dlc"):p.add_argument(name,type=P)
    p.add_argument("--work",type=P)
    p.add_argument("--originals-only",action="store_true")
    p.add_argument("--diagnostic",action="store_true",required=True)
    a=p.parse_args()
    iso,elf,dlc=[x.resolve() for x in (a.iso,a.elf,a.dlc)]
    print(json.dumps(verify_originals(iso,elf,dlc),indent=2))
    if not a.originals_only:
        need(a.work is not None,"--work required")
        work=a.work.resolve()
        need(all(work!=x and work not in x.parents for x in (iso,elf,dlc)),"work must be separate from originals")
        rebuild(iso,elf,dlc,work)
if __name__=="__main__":main()
