#!/usr/bin/env python3
import unittest
import runtime_overlay as o

def row(s):
 return b'\x01'+s.encode('cp932')+b'\0'
def advance(c):return 8
def encode(s):return s.encode('ascii')
def entry(body,spans):return {'record_sha256':o.sha(body),'spans':spans}

class OverlayTests(unittest.TestCase):
 def test_dispatch_exact_and_unknown(self):
  b=b'\x07\x02'+row('日本語')+b'\x03\xff'
  r=o.native_rows(b)
  p=entry(b,[o.span(b,r,[['Hola']])])
  self.assertEqual(o.dispatch(b,p,r[0][0]),{'kind':'dialogue','pages':[['Hola']],'resume':r[0][1],'terminal':3})
  self.assertIsNone(o.dispatch(b,p,0))
  self.assertIsNone(o.dispatch(b+b'\0',p,r[0][0]))
  p['spans'][0]['source_sha256']='0'*64
  self.assertIsNone(o.dispatch(b,p,r[0][0]))
 def test_duplicate_span_rejected(self):
  b=row('日本語')+b'\x03'
  s=o.span(b,o.native_rows(b),[['Hola']])
  self.assertIsNone(o.dispatch(b,entry(b,[s,s]),0))
 def test_opaque_gap_preservation(self):
  gap=b'\x03\x0b\x12\x00\x00\x07\x02'
  b=row('前')+gap+row('後')+b'\x09\xff'
  r=o.native_rows(b)
  p=entry(b,[o.span(b,[r[0]],[['Antes']]),o.span(b,[r[1]],[['Despues']])])
  expect=row('Antes')+gap+row('Despues')+b'\x09\xff'
  self.assertEqual(o.reference_replay(b,p,advance,encode),o.sha(expect))
 def test_choice_action_bytes(self):
  action=b'\x0c\x79\x00\x00\xff\x14'
  b=row('質問')+b'\x14\x02'+row('はい')+action+row('いいえ')+b'\xfd\xff'
  j=[['',['質問','はい','いいえ']]]
  # Use actual accented Spanish via a two-byte test codec for Sí.
  enc=lambda s:s.encode('utf8')
  e=[['',['Pregunta','Sí','No']]]
  sp=o.choice_plan(b,o.native_rows(b),j,e,advance,enc)
  self.assertEqual([x['kind'] for x in sp],['dialogue','option','option'])
  expected=b'\x01Pregunta\0\x14\x02\x01'+enc('Sí')+b'\0'+action+b'\x01No\0\xfd\xff'
  self.assertEqual(o.reference_replay(b,entry(b,sp),advance,enc),o.sha(expected))
 def test_ambiguous_choice_rejected(self):
  b=row('質問')+b'\x14\x02'+row('はい')+b'\x14'+row('いいえ')+b'\xfd'
  with self.assertRaises(ValueError):
   o.choice_plan(b,o.native_rows(b),[['',['質問','はい','いいえ']]],[['',['Pregunta','No','Sí']]],advance,encode)
 def test_bind_control_exact(self):
  b=row('日本￥語')+b'\x03'
  got=o.bind_controls(b,o.native_rows(b),[['',['日本￥語']]],[['',['Hola [￥] mundo']]])
  self.assertEqual(got[0]['tokens'][1]['native'],{'symbol':'￥','offset':5,'hex':'818f'})
  self.assertEqual(got[0]['tokens'][1]['editorial'],'[￥]')
  with self.assertRaises(ValueError):
   o.bind_controls(b,o.native_rows(b),[['',['日本￥語']]],[['',['Hola [＃] mundo']]])
 def test_special_terminal_page_count(self):
  b=row('日本語')+b'\x09\xff'
  with self.assertRaises(ValueError):
   o.dialogue_plan(b,o.native_rows(b),[['',['日本語']]],[['',[' '.join(['palabra']*100)]]],advance,encode)
if __name__=='__main__':unittest.main()
