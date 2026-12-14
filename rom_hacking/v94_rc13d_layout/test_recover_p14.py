import gzip, io, json, unittest, zipfile
from recover_p14 import recover, sha, check_manifest

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        deltas=[f"d{i}.gz" for i in range(12)]
        self.manifest={"version":"fixture","base":{"delta":deltas[0]},"font_base":{"delta":deltas[1]},
                       "dlc":[{"delta":v} for v in deltas[2:7]],
                       "font_dlc":[{"delta":v} for v in deltas[7:12]],"param_pbp_sha256":"fixture"}
        paths=["assets/"+v for v in deltas]+["menus/bank14_plan.json.gz","menus/system13_plan.json.gz"]
        self.blobs={p:gzip.compress(("payload "+p).encode(),mtime=0) for p in paths}
        self.items=[{"path":p,"bytes":len(v),"sha256":sha(v)} for p,v in self.blobs.items()]
        self.manifest_bytes=json.dumps(self.manifest).encode()

    def exe(self):
        return b"MZ"+b"noise".join(self.blobs.values())+self.manifest_bytes

    def test_exe(self):
        got=recover(self.exe(),"exe",self.items,self.manifest)
        self.assertEqual(got,{**self.blobs,"assets/manifest.json":self.manifest_bytes})

    def test_zip(self):
        z=io.BytesIO()
        with zipfile.ZipFile(z,"w") as f:
            for p,v in self.blobs.items():f.writestr("backup/"+p,v)
            f.writestr("backup/assets/manifest.json",self.manifest_bytes)
        self.assertEqual(recover(z.getvalue(),"zip",self.items,self.manifest),
                         {**self.blobs,"assets/manifest.json":self.manifest_bytes})

    def test_corrupt(self):
        b=bytearray(self.exe());b[15]^=1
        with self.assertRaises(ValueError):recover(bytes(b),"exe",self.items,self.manifest)

    def test_manifest_mismatch(self):
        b=self.exe().replace(b'"fixture"}',b'"unknown"}')
        with self.assertRaises(ValueError):recover(b,"exe",self.items,self.manifest)

    def test_inventory(self):
        with self.assertRaises(ValueError):check_manifest(self.manifest,self.items[:-1])

if __name__=="__main__":unittest.main()
