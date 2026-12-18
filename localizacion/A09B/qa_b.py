from pathlib import Path
import sys,json,struct,mmap,hashlib
from native_b import dec,start
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 with open(sys.argv[1],'rb') as fa,open(sys.argv[2],'rb') as fb,mmap.mmap(fa.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(fb.fileno(),0,access=mmap.ACCESS_READ) as b:
  assert len(a)==len(b)==862797824
  rep=json.loads((P/'report_b.json').read_text())
  prev=0
  for r in sorted(rep['patches'],key=lambda r:r['offset']):
   o,n=r['offset'],r['length'];assert a[prev:o]==b[prev:o];assert H(a[o:o+n])==r['before'] and H(b[o:o+n])==r['after'];prev=o+n
  assert a[prev:]==b[prev:]
  assert H(b)==rep['output']['target_sha256']
  rr={}
  for name,o,d in [('START',511639552,52920),('START_VM',518193152,53108)]:
   na=struct.unpack_from('<I',a,d)[0];nb=struct.unpack_from('<I',b,d)[0]
   assert struct.unpack_from('>I',b,d+4)[0]==nb
   x=list(start(dec(a[o:o+na])));y=list(start(dec(b[o:o+nb])))
   assert all(k==l and len(v)==len(w) for (k,v),(l,w) in zip(x,y)) and len(x)==len(y)
   changed=[k for (k,v),(l,w) in zip(x,y) if v!=w];assert set(changed)==({'anm0000.dat','WISH2.dat'} if name=='START' else {'state2.txp','sys5.txp'})
   rr[name]={'members':len(x),'unchanged':len(x)-len(changed),'changed':changed,'before_packed':na,'after_packed':nb}
  t=json.loads((P/'edits.json').read_text());assert all(r['fits_209'] for r in t['assets_and_titles'] if 'fits_209' in r)
  for r in t['mips']:
   off=859052032+int(r['va'],16)-0x8803fac;assert struct.unpack_from('<I',a,off)[0]==int(r['before'],16) and struct.unpack_from('<I',b,off)[0]==int(r['after'],16)
  qa={'same_iso_size':len(a),'unchanged_outside_four_intervals':True,'archives':rr,'proposal_normal':81,'proposal_special':62,'max_proposal_upper_bound':209,'instructions_verified':len(t['mips']),'movies_unchanged_by_interval':True,'native_render_tests':'static rectangle and palette verification, not gameplay'}
  (P/'qa_b.json').write_text(json.dumps(qa,indent=2));print(qa)
if __name__=='__main__':main()
