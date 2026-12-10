#!/usr/bin/env python3
"""RC12Q: fail-closed audio/narrative recovery gate (not a release certificate)."""
import argparse, hashlib, json, struct
from pathlib import Path

ORIGINAL = "afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"
ORIGINAL_SIZE = 854360064
SOUND = {
    "SOUND_01_JP.DAT": (199557121, "21ff9ee1c89f2e531fe64a3cfbed55e7dd5fe4c6d3dd208ba4c1147411d5ce6f"),
    "SOUND_02_JP.DAT": (16385, "b45a109066fe5dc7b9932e0d3be775355f2c9859268878b41971d2204faef33b"),
}
PACK = "db3c6660948b747eb9f8e027e40b0262d82d7ddf75680c8eb2030fc628e7ad0a"
JP_START = "16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"
GETTER = bytes.fromhex("d308023c0800e0032e334280")

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def read(f, o, n):
    f.seek(o)
    b = f.read(n)
    need(len(b) == n, "incomplete extent")
    return b

def extent(f, path, total):
    pvd = read(f, 16*2048, 2048)
    need(pvd[:7] == b"\x01CD001\x01", "invalid ISO9660")
    need(struct.unpack_from("<I", pvd, 80)[0]*2048 <= total, "truncated ISO volume")
    lba, n = struct.unpack_from("<I",pvd,158)[0], struct.unpack_from("<I",pvd,166)[0]
    for part in path.split("/"):
        need(lba*2048+n <= total, "directory outside ISO")
        buf = read(f,lba*2048,n)
        hits, i = [], 0
        while i < len(buf):
            ln = buf[i]
            if not ln:
                i = (i//2048+1)*2048
                continue
            r = buf[i:i+ln]
            need(len(r) == ln and ln >= 34, "invalid directory record")
            i += ln
            if r[33:33+r[32]].split(b";")[0].upper() == part.encode().upper():
                hits.append((struct.unpack_from("<I",r,2)[0],struct.unpack_from("<I",r,10)[0]))
        need(len(hits) == 1, "missing or duplicate member: "+part)
        lba,n = hits[0]
    need(lba*2048+n <= total, "member outside ISO: "+path)
    return lba*2048,n

def digest(f,o,n):
    h = hashlib.sha256()
    f.seek(o)
    while n:
        b = f.read(min(n,4*1024*1024))
        need(bool(b),"incomplete member")
        h.update(b)
        n -= len(b)
    return h.hexdigest()

def verify(path, control=False):
    total = path.stat().st_size
    need(total >= ORIGINAL_SIZE and total % 2048 == 0, "incomplete ISO")
    with path.open("rb") as f:
        report = {"bytes":total,"sha256":digest(f,0,total),"members":{},"release_allowed":False}
        if control:
            need(total == ORIGINAL_SIZE and report["sha256"] == ORIGINAL, "wrong original")
        for name in (*SOUND,"SCRIPTPACK.DAT","START_JP.LZS"):
            o,n = extent(f,"PSP_GAME/USRDIR/"+name,total)
            h = digest(f,o,n)
            report["members"][name] = {"offset":o,"bytes":n,"sha256":h}
            if name in SOUND:
                need((n,h) == SOUND[name], "original audio changed: "+name)
        if not control:
            need(report["members"]["SCRIPTPACK.DAT"]["sha256"] == PACK, "RC11O narrative pack missing or changed")
            need(report["members"]["START_JP.LZS"]["sha256"] != JP_START, "START remains original JP")
            o,n = extent(f,"PSP_GAME/SYSDIR/EBOOT.BIN",total)
            need(n >= 0x144844+len(GETTER) and read(f,o,4) == b"\x7fELF","expected cumulative decrypted ELF")
            need(read(f,o+0x144844,len(GETTER)) == GETTER,"audio getter is not original; reject diagnostic bypass")
        report["mode"] = "original_control" if control else "candidate_audio_and_pack"
    return report

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("iso",type=Path)
    p.add_argument("--control",action="store_true")
    a = p.parse_args()
    print(json.dumps(verify(a.iso,a.control),indent=2))
