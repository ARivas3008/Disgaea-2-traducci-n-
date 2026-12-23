import tempfile
import unittest
from pathlib import Path
import zipfile
from audit_inputs import audit_delta,audit_dlc,compare_dlc,EXPECTED


class InputAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)

    def delta(self,window):
        p=self.root/'synthetic.vcdiff'
        p.write_bytes(bytes.fromhex('d6 c3 c4 00 00')+bytes.fromhex(window))
        return p

    def test_valid_literal_window(self):
        # Target length 1; ADD size 1 (opcode 2); one invented byte.
        r=audit_delta(self.delta('00 07 01 00 01 01 00 41 02'))
        self.assertEqual(r['declared_target_bytes'],1)
        self.assertEqual(r['status'],'STRUCTURE_ONLY')

    def test_truncation(self):
        with self.assertRaises(ValueError):
            audit_delta(self.delta('00 07 01 00 01 01 00 41'))

    def test_sections_mismatch(self):
        with self.assertRaises(ValueError):
            audit_delta(self.delta('00 07 01 00 02 01 00 41 02'))

    def test_source_bound(self):
        with self.assertRaisesRegex(ValueError,'outside known bounds'):
            audit_delta(self.delta('01 05 05 07 01 00 01 01 00 41 02'), source_size=9)

    def test_zip_and_comparison(self):
        p=self.root/'synthetic.zip'
        with zipfile.ZipFile(p,'w') as z:
            for name in sorted(EXPECTED): z.writestr(name,b'own test data')
        r=audit_dlc(p)
        self.assertEqual(r['unique_payloads'],1)
        self.assertEqual(r['count'],18)
        old={'dlc':r['entries']}
        self.assertEqual(compare_dlc(r,old)['matches_historical'],18)
        old={'dlc':[dict(x,sha256='0'*64) for x in r['entries']]}
        self.assertEqual(compare_dlc(r,old)['matches_historical'],0)

    def test_incomplete_zip(self):
        p=self.root/'synthetic.zip'
        with zipfile.ZipFile(p,'w') as z: z.writestr('DL_JP_00.EDAT',b'own test data')
        with self.assertRaises(ValueError): audit_dlc(p)

if __name__=='__main__': unittest.main()
