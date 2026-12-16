"""Synthetic regression tests for A11 helpers. No game bytes required."""
import struct, tempfile, unittest
from pathlib import Path
import a11_dlc_banners as m
def edat(s):
    h=bytearray(16+44*2+8)
    h[:8]=b"NISPACK\0";struct.pack_into("<I",h,12,2)
    h[16:21]=b"other";struct.pack_into("<II",h,48,104,8)
    name=b"start_jp.lzs"
    h[60:60+len(name)]=name;struct.pack_into("<II",h,92,len(h),len(s))
    h[104:112]=b"abcdefgh"
    return bytes(h)+s
def block(b):return struct.pack("<I",len(b)+4)+b
def blocks(y):
    p=16
    for k in range(struct.unpack_from("<I",y)[0]):
        n=struct.unpack_from("<I",y,p)[0];yield k,p+4,y[p+4:p+n];p+=n
    assert p==len(y)
class Tests(unittest.TestCase):
    def setUp(self):
        self.old=edat(b"x"*24)
        self.b0=struct.pack("<H",9001)+b"a"*58
        self.b1=struct.pack("<H",9001)+b"b"*74
        self.other=b"c"*60
        self.y=struct.pack("<I",3)+bytes(12)+block(self.other)+block(self.b0)+block(self.other)
    def test_replace(self):
        new=m.replace_edat(self.old,lambda s:b"y"*30)
        self.assertEqual(m.locate(new),(60,112,30))
        self.assertEqual(new[104:112],b"abcdefgh")
    def test_identity(self):self.assertEqual(m.replace_edat(self.old,lambda s:s),self.old)
    def test_header(self):
        with self.assertRaises(ValueError):m.locate(b"bad")
    def test_truncated(self):
        with self.assertRaises(ValueError):m.locate(self.old[:-1])
    def test_trailing(self):
        with self.assertRaises(ValueError):m.locate(self.old+b"z")
    def test_duplicate(self):
        bad=bytearray(self.old);bad[16:28]=b"start_jp.lzs"
        with self.assertRaises(ValueError):m.locate(bad)
    def test_offset(self):
        bad=bytearray(self.old);struct.pack_into("<I",bad,92,90)
        with self.assertRaises(ValueError):m.locate(bad)
    def test_short_transform(self):
        with self.assertRaises(ValueError):m.replace_edat(self.old,lambda s:b"bad")
    def test_neighbors(self):
        z=m.replace_block(self.y,self.b1,blocks,m.sha(self.b0),m.sha(self.b1))
        self.assertEqual([b for _,_,b in blocks(z)],[self.other,self.b1,self.other])
    def test_before_hash(self):
        with self.assertRaises(ValueError):m.replace_block(self.y,self.b1,blocks,"bad",m.sha(self.b1))
    def test_after_hash(self):
        with self.assertRaises(ValueError):m.replace_block(self.y,self.b1,blocks,m.sha(self.b0),"bad")
    def test_variant(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            for i in range(3):(p/f"DL_JP_{i:02}.EDAT").write_bytes(self.old)
            self.assertEqual(m.read_variant(p,0,3,m.sha(self.old)),self.old)
    def test_bad_variant(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            for i in range(3):(p/f"DL_JP_{i:02}.EDAT").write_bytes(self.old)
            (p/"DL_JP_02.EDAT").write_bytes(edat(b"y"*30))
            with self.assertRaises(ValueError):m.read_variant(p,0,3,m.sha(self.old))
if __name__=="__main__":unittest.main()
