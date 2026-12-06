#!/usr/bin/env python3
"""RC03 offline ELF patch preparation. Developer-only; NOT a certified EBOOT.
Requires a decrypted, independently verified ELF and a separately audited cave.
No guessing caves, no RAM writes, no ISO changes.
"""
import argparse, hashlib, json, pathlib, re, struct

HERE = pathlib.Path(__file__).resolve().parent
def need(ok, message):
    if not ok:
        raise ValueError(message)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def u32(data, off):
    return struct.unpack_from("<I", data, off)[0]
def jump(pc, dst):
    need(pc % 4 == dst % 4 == 0 and ((pc+4)^dst)&0xf0000000 == 0, "MIPS J region/alignment")
    return struct.pack("<I", 0x08000000 | ((dst >> 2)&0x03ffffff))
def decode_jump(pc, data):
    w = u32(data, 0)
    need(w>>26 == 2, "Not J")
    return ((pc+4)&0xf0000000) | ((w&0x03ffffff)<<2)
def recover():
    # Extract the exact historical hook without importing websocket or running it.
    src = (HERE/"probe_proportional_runtime.py").read_text(encoding="utf8")
    qa = json.loads((HERE/"QA_PROPORTIONAL_RUNTIME.json").read_text(encoding="utf8"))["renderer"]
    body = re.search(r'HOOK=bytes.fromhex\((.*?)\)',src,re.S).group(1)
    hook = bytes.fromhex("".join(re.findall(r'"([0-9a-f]+)"',body)))
    site = int(qa["cursor_load"],16)
    old = bytes.fromhex(qa["original_site_hex"])
    need(len(hook)==qa["hook_bytes"] and sha(hook)==qa["hook_sha256"],"Historical hook mismatch")
    need(hook[:4]==old[:4] and hook[-4:]==old[4:],"Original instructions not preserved")
    need(decode_jump(int(qa["temporary_ram_cave"],16)+64,hook[64:68])==site+8,"Return target")
    return site,old,hook

def executable_offset(data, address, size, bias):
    need(data[:7]==b"\x7fELF\x01\x01\x01" and len(data)>=52,"Decrypted ELF32 little-endian required")
    need(struct.unpack_from("<H",data,18)[0]==8,"Not MIPS ELF")
    phoff=u32(data,28)
    ents,n=struct.unpack_from("<HH",data,42)
    need(ents>=32 and 0<n<1024 and phoff+ents*n<=len(data),"Program header bounds")
    matches=[]
    for i in range(n):
        typ,off,va,pa,filesz,memsz,flags,align=struct.unpack_from("<8I",data,phoff+i*ents)
        if typ!=1 or not flags&1:
            continue
        need(filesz<=memsz and off+filesz<=len(data),"PT_LOAD bounds")
        delta=address-(bias+va)
        if 0<=delta and delta+size<=filesz:
            matches.append(off+delta)
    need(len(matches)==1,"Range not uniquely backed by executable PT_LOAD bytes")
    return matches[0]

def prepare(data, cert):
    site, old, hook = recover()
    need(sha(data)==cert["elf_sha256"],"Wrong decrypted ELF")
    bias=int(cert["load_bias"],0); cave=int(cert["cave_address"],0)
    need(cert["game"]=="ULJS00183 v1.02","Wrong game/version certificate")
    # This attestation must be supported by separate disassembly/relocation review.
    need(cert.get("review_no_live_code_data_or_relocations") is True and cert.get("review_reference"),"Missing independent cave review")
    need(cave%4==0 and (cave+len(hook)<=site or site+8<=cave),"Cave alignment/overlap")
    so=executable_offset(data,site,8,bias)
    co=executable_offset(data,cave,len(hook),bias)
    need(co+len(hook)<=so or so+8<=co,"Overlapping file ranges")
    need(data[so:so+8]==old,"Original site mismatch")
    expected=bytes.fromhex(cert["cave_original_hex"])
    need(len(expected)==len(hook) and data[co:co+len(hook)]==expected,"Cave preimage mismatch")
    # All internal branches are relative; relocate only absolute J instructions.
    relocated=hook[:64]+jump(cave+64,site+8)+hook[68:]
    entry=jump(site,cave)+bytes(4)
    need(decode_jump(site,entry)==cave and decode_jump(cave+64,relocated[64:])==site+8,"Jump roundtrip")
    out=bytearray(data);out[so:so+8]=entry;out[co:co+len(hook)]=relocated
    restored=bytearray(out);restored[so:so+8]=old;restored[co:co+len(hook)]=expected
    need(restored==data and len(out)==len(data),"Reversal failed")
    return bytes(out),{"source":sha(data),"output":sha(out),"site_offset":so,"cave_offset":co,"runtime_certified":False,"warning":"ELF only; PSP loader, relocations, encrypted container and clean PPSSPP boot not validated"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("elf",type=pathlib.Path);p.add_argument("certificate",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path);a=p.parse_args()
    need(not a.output.exists(),"Output must be new")
    data,qa=prepare(a.elf.read_bytes(),json.loads(a.certificate.read_text(encoding="utf8")))
    with a.output.open("xb") as f:f.write(data)
    print(json.dumps(qa,indent=2))
if __name__=="__main__":main()
