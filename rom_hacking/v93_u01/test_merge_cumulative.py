#!/usr/bin/env python3
import base64
import pathlib
import tempfile
import unittest
import zlib

from merge_cumulative import merge_members, range_patch, apply_xor, sha, stream_hash

class MergeTests(unittest.TestCase):
    def test_disjoint_and_identical(self):
        old = {"talk": b"JP", "font": b"old", "anm": b"JP", "unchanged": b"!"}
        native = dict(old, talk=b"ES", font=b"new")
        graph = dict(old, font=b"new", anm=b"ES")
        merged, report = merge_members(old, native, graph)
        self.assertEqual(merged, dict(old, talk=b"ES", font=b"new", anm=b"ES"))
        self.assertEqual({n: r["source"] for n, r in report.items()},
                         {"talk": "narrative_system", "font": "identical", "anm": "graphics"})
        self.assertEqual(old["talk"], b"JP")

    def test_conflict(self):
        with self.assertRaisesRegex(ValueError, "Conflicting changes"):
            merge_members({"x": b"0"}, {"x": b"1"}, {"x": b"2"})

    def test_order_and_inventory(self):
        with self.assertRaisesRegex(ValueError, "Member layout"):
            merge_members({"x": b"0", "y": b"1"}, {"y": b"1", "x": b"0"},
                          {"x": b"0", "y": b"1"})
        with self.assertRaisesRegex(ValueError, "Member layout"):
            merge_members({"x": b"0"}, {}, {"x": b"0"})

    def test_xor(self):
        old, new = b"JP data", b"ES data"
        d = bytes(a ^ b for a, b in zip(old, new))
        r = {"name": "example", "size": len(old), "sha256_original": sha(old),
             "sha256_modified": sha(new),
             "xor_zlib_base64": base64.b64encode(zlib.compress(d)).decode()}
        self.assertEqual(range_patch(old, r), new)
        self.assertEqual(apply_xor(new, r, 0, len(new)), old)
        with self.assertRaisesRegex(ValueError, "Original range hash"):
            range_patch(new, r)
        with self.assertRaisesRegex(ValueError, "Patched range hash"):
            range_patch(old, dict(r, sha256_modified="wrong"))
        with self.assertRaisesRegex(ValueError, "XOR length"):
            apply_xor(old, r, 0, len(old)-1)

    def test_stream_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / "fixture"
            p.write_bytes(b"0123456789")
            self.assertEqual(stream_hash(p, 10, [(1, b"AB"), (7, b"XY")]), sha(b"0AB3456XY9"))
            self.assertEqual(stream_hash(p, 5), sha(b"01234"))
            self.assertEqual(p.read_bytes(), b"0123456789")
            with self.assertRaisesRegex(ValueError, "Overlapping"):
                stream_hash(p, 10, [(1, b"AB"), (2, b"C")])
            with self.assertRaisesRegex(ValueError, "Unexpected EOF"):
                stream_hash(p, 11)

if __name__ == "__main__":
    unittest.main()
