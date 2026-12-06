import unittest
from persistent_layout import paginate, GROUPS

# Advance fixture measured from RC04 FTD hash 93c34ea... (see QA_STATIC.json).
# 36 glyphs used by the three pinned editorial groups. No game files needed.
ADV = {c:8 for c in 'CDNOPYZabcdefhmnoqstuvy¿áé?'}
ADV.update({' ':5,'!':4,',':4,'.':4,'i':3,'l':4,'r':6,'¡':4,'—':13})

def advance(c):return ADV[c]
def encode(s):return b''.join(b'\xf0\x40' for c in s if advance(c)>0)

class LayoutRegression(unittest.TestCase):
    def test_adell_not_three_rows(self):
        pages=paginate(GROUPS[1][3],340,101,advance,encode)
        self.assertEqual(pages, [['No hace falta todo esto. Con que yo encuentre','al rey demonio Zenon, basta.']])
        self.assertEqual([sum(map(advance,s)) for s in pages[0]],[326,193])
    def test_narrower_profile(self):
        pages=paginate(GROUPS[1][3],272,81,advance,encode)
        self.assertEqual(pages,[['No hace falta todo esto. Con que yo','encuentre al rey demonio Zenon, basta.']])
    def test_all_probe_groups(self):
        for _,_,_,text in GROUPS:
            pages=paginate(text,340,101,advance,encode)
            lines=[s for p in pages for s in p]
            self.assertEqual(' '.join(lines),text)
            self.assertTrue(all(len(p)<=3 for p in pages))
            self.assertTrue(all(len(encode(s))+1<=101 and sum(map(advance,s))<=340 for s in lines))
            for a,b in zip(lines,lines[1:]):
                c=a+' '+b.split(' ')[0]
                self.assertTrue(len(encode(c))+1>101 or sum(map(advance,c))>340)
    def test_byte_limit_not_character_cap(self):
        self.assertEqual(paginate('i '*20+'i',340,101,advance,encode),[['i '*20+'i']])
        self.assertEqual(paginate('i i i i',340,8,advance,encode),[['i i','i i']])
    def test_controls_and_invalid_whitespace(self):
        for text in ['a  b','a ＄ b','a\n b',' a','a ']:
            with self.assertRaises(ValueError):paginate(text,340,101,advance,encode)
    def test_word_overflows(self):
        with self.assertRaises(ValueError):paginate('aaaa',340,8,advance,encode)
        with self.assertRaises(ValueError):paginate('aaaa',31,101,advance,encode)

if __name__=='__main__':unittest.main()
