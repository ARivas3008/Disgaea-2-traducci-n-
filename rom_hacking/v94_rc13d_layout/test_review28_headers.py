import unittest
from review28_headers import centered_header,SHOP_HEADER

class HeaderTests(unittest.TestCase):
    def test_all_widths(self):
        for w in range(1,449):
            h=centered_header(advance=w,ink_left=0,ink_right=w,y=25,height=22,text_y=29)
            self.assertGreaterEqual(h.x,8)
            self.assertLessEqual(h.x+h.width,472)
            self.assertEqual(h.width,w+16+(w%2))
            self.assertLessEqual(abs(2*h.text_x+w-480),1)
            self.assertEqual((h.y,h.height,h.text_y),(25,22,29))
            self.assertGreaterEqual(h.text_x-h.x,8)
            self.assertGreaterEqual(h.x+h.width-h.text_x-w,8)
    def test_bearings(self):
        for w in range(1,401):
            for l in range(-3,4):
                for r in range(-3,4):
                    if w+r<=l:continue
                    h=centered_header(advance=w,ink_left=l,ink_right=w+r,y=25,height=22,text_y=29)
                    self.assertEqual(2*h.x+h.width,480)
                    self.assertLessEqual(abs(2*h.text_x+l+w+r-480),1)
                    self.assertGreaterEqual(min(h.text_x,h.text_x+l)-h.x,8)
                    self.assertGreaterEqual(h.x+h.width-max(h.text_x+w,h.text_x+w+r),8)
    def test_reject(self):
        for a,l,r in [(449,0,449),(448,-2,448),(300,0,500),(0,0,0)]:
            with self.assertRaises(ValueError):
                centered_header(advance=a,ink_left=l,ink_right=r,y=25,height=22,text_y=29)
    def test_text_retained(self):
        self.assertEqual(SHOP_HEADER,"Compañía Rosen Queen, sucursal de la aldea de Holt")
        self.assertNotIn("\n",SHOP_HEADER)

if __name__=="__main__": unittest.main()
