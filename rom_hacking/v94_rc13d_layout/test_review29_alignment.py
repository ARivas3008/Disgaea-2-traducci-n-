import unittest
from review29_alignment import *

def m(w): return Measure(w,0,w)

class Tests(unittest.TestCase):
    def test_shop_all(self):
        for i in SHOP_IDS:
            for w in (50,100,300,448):
                h=shop_header(role="verified_shop_title",measurement=m(w),
                    y=25,height=22,text_y=29)
                self.assertEqual(2*h.x+h.width,480)
                self.assertEqual((h.y,h.height,h.text_y),(25,22,29))
                self.assertLessEqual(abs(2*h.text_x+w-480),1)
        with self.assertRaises(ValueError):
            shop_header(role="dialogue",measurement=m(90),y=25,height=22,text_y=29)
        with self.assertRaises(ValueError):
            shop_header(role="verified_shop_title",measurement=m(449),y=25,height=22,text_y=29)
    def test_records(self):
        # Synthetic widths; include time, counts, percent and full count/total.
        rows=tuple(Row(m(w),((m(8),m(64),m(112)),),i*15)
                   for i,w in enumerate((144,112,90,160,130,208,230,80)))
        g=align_rows(rows,left=16,right=464)
        self.assertEqual(g.value_ink_rights,(464,))
        for r,a,x in zip(rows,g.value_origins,g.label_origins):
            self.assertEqual(x,16)
            self.assertTrue(all(y+v.ink_right==464 for y,v in zip(a[0],r.slots[0])))
        self.assertEqual(g.ys,tuple(r.y for r in rows))
    def test_options_alternatives(self):
        # Different state lengths, including two/three simultaneously visible choices.
        rows=(Row(m(90),((m(9),m(13)),),30),
              Row(m(100),((m(15),m(22)),(m(15),m(30))),45),
              Row(m(120),((m(36),),(m(48),),(m(54),)),60),
              Row(m(115),((m(80),m(108)),),75))
        g=align_rows(rows,left=20,right=460)
        for r,origins in zip(rows,g.value_origins):
            prior=20+r.label.advance+8
            for edge,slot,positions in zip(g.value_ink_rights[-len(r.slots):],r.slots,origins):
                self.assertTrue(all(x+v.ink_right==edge for x,v in zip(positions,slot)))
                self.assertGreaterEqual(min(x+v.lo for x,v in zip(positions,slot)),prior)
                prior=max(x+v.hi for x,v in zip(positions,slot))+8
        self.assertEqual(g.ys,(30,45,60,75))
    def test_bearings(self):
        for a in range(1,81):
            for l in range(-3,4):
                for t in range(-3,4):
                    v=Measure(a,l,a+t) if l<a+t else None
                    if v is None:continue
                    r=Row(Measure(100,-2,98),((v,),),10)
                    g=align_rows((r,),left=8,right=472)
                    x=g.value_origins[0][0][0]
                    self.assertEqual(x+v.ink_right,g.value_ink_rights[0])
                    self.assertLessEqual(x+v.hi,472)
                    self.assertGreaterEqual(x+v.lo,g.label_origins[0]+r.label.hi+8)
    def test_controls(self):
        self.assertEqual(verify_control(left=16,right=464,label_origin=16,label=m(100),
            control_x=280,control_width=160),(280,160))
        for x,w in ((100,100),(280,200)):
            with self.assertRaises(ValueError):
                verify_control(left=16,right=464,label_origin=16,label=m(100),
                    control_x=x,control_width=w)
    def test_reject(self):
        for rows in ((Row(m(420),((m(40),),),10),),
                     (Row(m(100),(),10),),
                     (Row(m(100),((m(40),),),272),)):
            with self.assertRaises(ValueError):align_rows(rows,left=8,right=472)

if __name__=="__main__":unittest.main()
