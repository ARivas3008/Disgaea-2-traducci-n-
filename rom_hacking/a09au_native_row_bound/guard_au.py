"""Scoped native glyph writer safety guard. Preserve row count and all command semantics."""
import struct
def w(*v):return struct.pack('<%dI'%len(v),*v)
def jump(a):return 0x08000000|((a>>2)&0x3ffffff)
def patch_guard(e):
 def off(a):return a-0x08804000+0x54
 site=off(0x08891ac8);cave=off(0x088918f0)
 assert e[site:site+8]==w(0x86453864,0x86433862)
 assert e[cave-8:cave]==w(0x0a22464b,0) and e[cave:cave+16]==bytes(16)
 # On the taken (safe) path index $3 and row $5 are exactly the original registers.
 # On overflow jump to the native character budget decrement, after consuming the input glyph.
 # Delay slot at 08891900 is the existing 'li $3,0x81'; scratch $3 is dead on skip path.
 assert e[cave+16:cave+20]==w(0x24030081)
 b=0x14a00000|((0x08891ad0-(0x088918f4+4))//4 & 0xffff)
 changes=[(site,w(jump(0x088918f0),0x86433862)),(cave,w(0x2c650037,b,0x86453864,jump(0x08891b40)))]
 a=bytearray(e)
 for o,v in changes:a[o:o+len(v)]=v
 return bytes(a),changes
