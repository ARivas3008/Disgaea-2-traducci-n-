#!/usr/bin/env python3
"""Runtime-only proportional FontB advance diagnostic for ULJS00183 v1.02.

Requires a locally running PPSSPP 1.20.4 diagnostic ISO with the RC03
private F040–F0BB FontB alias map and remote debugger enabled.
Dependency websocket-client is for developers ONLY, not the final patch.
Does not write ISO, EBOOT, save data or user files. The test hook lives in
an observed zero-filled RAM area; that area is NOT a certified ELF cave.
Run while the game is in the dialogue scene. --restore removes the hook.
"""
import argparse, base64, json, struct
import websocket

SITE=0x088A9D1C
CAVE=0x08801000
ORIGINAL=bytes.fromhex("c801a38f21a8a302")
JUMP=bytes.fromhex("0004200a00000000")
# Machine code matches the observed dynamic test, not a permanent PRX patch.
HOOK=bytes.fromhex(
    "c801a38ff00008240d00481600000000c508083cc85b088d0900001160232926"
    "404809002140090100000995024a09000f00282d020000110f00082423180901"
    "49a7220a21a8a302")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("port",type=int);p.add_argument("--restore",action="store_true")
    a=p.parse_args()
    ws=websocket.create_connection(f"ws://127.0.0.1:{a.port}/debugger",
                                    subprotocols=["debugger.ppsspp.org"],timeout=5)
    ticket=0
    def request(event,**kw):
        nonlocal ticket
        ticket+=1;ws.send(json.dumps(dict(event=event,ticket=ticket,**kw)))
        while True:
            r=json.loads(ws.recv())
            if r.get("ticket")==ticket:
                if r.get("event")=="error":raise RuntimeError(r)
                return r
    def read(addr,n):
        # PPSSPP JIT replaces words in raw memory with block markers.
        # Disassembly reports the underlying guest instructions.
        lines=request("memory.disasm",address=addr,count=n//4)["lines"]
        if len(lines)!=n//4 or any(l["address"]!=addr+4*i or l["addressSize"]!=4 for i,l in enumerate(lines)):
            raise RuntimeError("Unexpected disassembly boundaries")
        return b"".join(struct.pack("<I",l["encoding"]) for l in lines)
    def write(addr,b):
        request("memory.write",address=addr,base64=base64.b64encode(b).decode())
        if read(addr,len(b))!=b:raise RuntimeError("Memory readback mismatch")
    try:
        game=request("game.status")["game"]
        if game["id"]!="ULJS00183" or game["version"]!="1.02":
            raise ValueError("Wrong game/version")
        status=request("cpu.status")
        if CAVE<=status["pc"]<CAVE+len(HOOK):raise ValueError("Pause outside hook")
        if status["stepping"] is not True:
            raise ValueError("Pause CPU in debugger before invoking")
        # Verify exact bytes before writing. No automatic address discovery.
        if a.restore:
            if read(SITE,8)!=JUMP or read(CAVE,len(HOOK))!=HOOK:
                raise ValueError("Unexpected hook")
            write(SITE,ORIGINAL);write(CAVE,bytes(len(HOOK)))
        else:
            if read(SITE,8)!=ORIGINAL or any(read(CAVE,len(HOOK))):
                raise ValueError("Original instructions or scratch area differ")
            write(CAVE,HOOK);write(SITE,JUMP)
        print("Verified RAM write. Resume manually in PPSSPP.")
    finally:ws.close()

if __name__=="__main__":main()
