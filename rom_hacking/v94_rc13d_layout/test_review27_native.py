#!/usr/bin/env python3
"""P15B synthetic native-stub and layout tests; optional exact original START."""
import struct,sys,unittest
from pathlib import Path
import review27_native as n

def run_stub(value):
    base=n.VA+n.OLD_SIZE; r=[0]*32; r[4]=0x12345678;r[5]=0x1000;r[31]=0xabcdef
    mem={base+i:v for i,v in enumerate(n.STUB)}
    mem.update({0x1000+i:v for i,v in enumerate(value+b"\0")})
    pc=base
    def step(pc,delay=False):
        w=struct.unpack_from("<I",n.STUB,pc-base)[0]
        op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;imm=w&65535
        si=imm if imm<32768 else imm-65536
        dest=None
        if w==0:pass
        elif op==15:r[rt]=imm<<16
        elif op==13:r[rt]=r[rs]|imm
        elif op==9:r[rt]=(r[rs]+si)&0xffffffff
        elif op==36:r[rt]=mem[r[rs]+si]
        elif op==0 and w&63==33:r[rd]=(r[rs]+r[rt])&0xffffffff
        elif op==5:dest=pc+4+si*4 if r[rs]!=r[rt] else pc+8
        elif op==2:dest=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
        else:raise AssertionError(hex(w))
        r[0]=0
        if delay:assert dest is None
        return dest
    for _ in range(200):
        dest=step(pc)
        if dest is None:pc+=4;continue
        step(pc+4,True)
        if dest in (0x08811560,0x08d44bdc):
            assert r[4]==0x12345678 and r[31]==0xabcdef
            z=bytearray();p=r[5]
            while mem[p]:z.append(mem[p]);p+=1
            return dest,bytes(z)
        pc=dest
    raise AssertionError("stub did not exit")

class Tests(unittest.TestCase):
    def test_stub(self):
        key=b"Hija del rey demoni";full=key+b"o"
        self.assertEqual(run_stub(key),(0x08811560,full))
        vals={key[:i] for i in range(len(key))}|{full,key+b"x",b"Cartera",b"Vendedora musical"}
        vals|={key[:i]+b"X"+key[i+1:] for i in range(len(key))}
        for v in vals:self.assertEqual(run_stub(v),(0x08d44bdc,v))
    def test_patch(self):
        e=bytearray(3713152);e[:4]=b"\x7fELF";n.put32(e,28,0x18cb00)
        seg=0x18cb40
        for off,val in [(4,n.FO),(8,n.VA),(16,n.OLD_SIZE),(20,n.OLD_SIZE)]:n.put32(e,seg+off,val)
        e[0x18e0ac:0x18e0b4]=bytes.fromhex("d408083c344c0835")
        for p in n.SITE_OFFSETS:e[p:p+4]=bytes.fromhex("f712350e")
        e[n.RESIDENT_END]=123
        z=n.patch_title(bytes(e));self.assertEqual(z[n.RESIDENT_END:],e[n.RESIDENT_END:])
        self.assertEqual(n.u32(z,seg+16),19236)
        self.assertEqual(z[n.FO+n.OLD_SIZE:n.FO+n.OLD_SIZE+100],n.STUB)
        for p in n.SITE_OFFSETS:self.assertEqual(z[p:p+4],bytes.fromhex("b016350e"))
        e[n.FO+n.OLD_SIZE]=1
        with self.assertRaises(ValueError):n.patch_title(bytes(e))
    def test_layout(self):
        for w in range(0,449):
            for anchor in ("left","center","right"):
                x,ww=n.panel([w],anchor)
                self.assertTrue(x>=8 and x+ww<=472 and ww>=w+16)
        with self.assertRaises(ValueError):n.panel([449])
        self.assertEqual(n.columns([150,180,90],[10,80,40],100,16,464),[(16,454),(16,384),(16,424)])
        with self.assertRaises(ValueError):n.columns([350],[10],100,16,464)
        with self.assertRaises(ValueError):n.columns([100],[101],100,16,464)
    def test_scan(self):
        e=bytearray(0x162000);p=100
        struct.pack_into("<4I",e,p-8,0x0e244856,0x24040000+871,0x0e2448e8,0x00402021)
        self.assertEqual(n.scan_sites(e)[0]["id"],871)
        e[p-4]^=1
        self.assertEqual(n.scan_sites(e),[])
    def test_font(self):
        if ORIGINAL is None:self.skipTest("original START not supplied")
        b=ORIGINAL.read_bytes()
        self.assertEqual(n.sha(b),"16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18")
        m=n.members(n.decode(b))
        a=m["FontB0000.txp"];z=n.patch_ellipsis(m["fontB.fnt"],m["fontB.ftd"],a)
        self.assertEqual(n.sha(z),"c74e894bbbf8fb11e94e63c3f551cb92647ef8f209478cd23add89fef638d7c3")
        self.assertEqual(sum(x!=y for x,y in zip(a,z)),32)
        with self.assertRaises(ValueError):n.patch_ellipsis(m["fontB.fnt"],m["fontB.ftd"],z)

# A fixture can be supplied through the environment for unittest discovery.
# Preserve direct invocation with an optional positional START file.
import os
ORIGINAL=Path(os.environ["D2_ORIGINAL_START"]) if os.environ.get("D2_ORIGINAL_START") else None
if __name__=="__main__":
    if len(sys.argv)>1 and not sys.argv[1].startswith("-") and Path(sys.argv[1]).is_file():
        ORIGINAL=Path(sys.argv.pop(1))
    unittest.main()
