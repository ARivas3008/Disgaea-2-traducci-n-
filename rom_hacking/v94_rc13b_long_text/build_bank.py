#!/usr/bin/env python3
"""RC13B diagnostic: construct the exact tested disk-backed FontB bank.
Inputs are private RC13A ELF and audit JSON; no commercial binaries distributed.
"""
import argparse, hashlib, json, struct
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def fnv(b):
    h=2166136261
    for x in b:h=((h^x)*16777619)&0xffffffff
    return h
# Native FontB alias encoding, recovered from the historical font manifest.
ALIASES=dict(zip("áéíóúÁÉÍÓÚñÑüÜäàìùāō",range(0x40,0x54)))
ALIASES.update(dict(zip("¡¿«»º—·",range(0x54,0x5b))))
def encode(s):
    out=bytearray()
    for c in s:
        if c in ALIASES:out.extend((0xf0,ALIASES[c]))
        elif c=="−":out.extend(b"\x81|")
        else:out.extend(c.encode("cp932"))
    return bytes(out)
def make_bank(audit):
    entries=sorted({r["es"] for r in audit["records"] if r["status"]=="overflow"}|{"Anim. aliados","Anim. enemigos","Vendedora de armaduras","Guía Mundo de Objetos"})
    need(len(entries)==1570,"bank count")
    bank=bytearray()
    for s in entries:
        b=encode(s)
        need(len(b)<=107 and b"\x00" not in b and b"~{ES" not in b,"row")
        row=(b+b"\x00").ljust(108,b"\x00")
        bank.extend(row+struct.pack("<I",fnv(row)))
    need(H(bank)=="762b2199625c2aaccb3bae2f31125b9bf5d2bf2689aaa4eeca2ddbb232dafdb4","bank hash")
    return entries,bytes(bank)
def main():
    p=argparse.ArgumentParser()
    for n in ("elf","audit","output"):p.add_argument(n,type=Path)
    a=p.parse_args()
    need(not a.output.exists(),"new output only")
    b=a.elf.read_bytes()
    need(H(b)=="ec17f7dae7a4a38683e731d4b0d8506391980b5635dac3bc0f6c92c4759a41ef","RC13A ELF pin")
    entries,bank=make_bank(json.loads(a.audit.read_text()))
    code=bytes.fromhex(Path(__file__).with_name("resident.hex").read_text())
    need(len(code)==1072 and H(code)=="640704864c721a7ad2506a25eb46680db6766a98080ffc64eb06b4161e6567f1","resident code")
    out=bytearray(b)
    need(not any(b[0x18d850:0x18d850+len(code)]) and not any(b[0x190000:0x190000+len(bank)]),"unused intervals")
    need(b[0xa479c:0xa47a4]==bytes.fromhex("c0fdbd275c00bfaf"),"hook preimage")
    need(struct.unpack_from("<II",b,0x18cb50)==(0x3380,0x3380),"segment sizes")
    out[0x18d850:0x18d850+len(code)]=code
    out[0x190000:0x190000+len(bank)]=bank
    struct.pack_into("<II",out,0x18cb50,0x3380+len(code),0x3380+len(code))
    struct.pack_into("<II",out,0xa479c,0x08000000|((0x08d44380>>2)&0x3ffffff),0)
    need(out[0x1c0000:]==b[0x1c0000:],"prior row banks")
    need(H(out)=="1cccc1733655ae464e4f160e64345faf0d48424ca99005ce53858e759e0aef3a","output ELF hash")
    a.output.write_bytes(out)
    print("Exact RC13B diagnostic ELF reproduced:",H(out))
if __name__=="__main__":main()
