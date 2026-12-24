"""Restore independent TOTAL and COMBO texture cells from exact A09Z in A09AC."""
import sys,mmap,json,hashlib,struct
from pathlib import Path
# Run alongside the prior A09AC/A09AB reconstruction helpers.
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ac_work'))
from probe import Virtual
from native_b import start,dec,decode
from fix_vote import exact_encode,compose,sha
import fix_vote
import numpy as np
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
AC='739165e1cdcc2cd4be2423cc51cbd6e9e0a798eefc94fa6803de58856696d6d3'
AC_PATCH='76dc4831e7f21c5bf18dfb42f0d1c9700382d69a22fba37f13cf378e701ee6d9'
Z_PATCH='da907679b9dcbc80758dc8f0969207301b32e45a377ee2c241790cc381bb3478'
OLD_TEX='b96d1f60ac40a28d29aad58bd4197a9a8e04a61f168bd8fa3d5b8444ebe68477'
GOOD_TEX='dc466cb9443b8ee70610f34fca04a99c64215a9ee840561a3d78302aef69b369'
PATH='/PSP_GAME/USRDIR/START_VM_JP.LZS'
def main(src,base,zpatch,out):
 with src.open('rb') as f,base.open('rb') as g,zpatch.open('rb') as z,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d,mmap.mmap(z.fileno(),0,access=mmap.ACCESS_READ) as zd:
  assert sha(s)==JP and sha(d)==AC_PATCH and sha(zd)==Z_PATCH
  v=Virtual(d,s);zz=Virtual(zd,s);t=v.tree()
  o,n=t[PATH];blob=v.read(o,n);raw=dec(blob);m=dict(start(raw));old=m['sys5.txp'];good=dict(start(dec(zz.read(*zz.tree()[PATH]))))['sys5.txp']
  assert sha(old)==OLD_TEX and sha(good)==GOOD_TEX and len(old)==len(good) and raw.count(old)==1
  _,a,pa=decode(old);_,b,pb=decode(good)
  assert a.shape==b.shape==(128,256) and np.array_equal(pa,pb) and old[:-a.size//2]==good[:-b.size//2]
  yy,xx=np.where(a!=b);assert (int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max()))==(3,36,252,53)
  # The game samples these independently: left TOTAL x=0..119; right COMBO x=120..255.
  e=v.read(*t['/PSP_GAME/SYSDIR/EBOOT.BIN']);word=lambda q:struct.unpack_from('<I',e,q)[0]
  native_words={0xd20b0:0x24020024,0xd20b8:0x24020088,0xd20c0:0x24020012,0xd20f8:0x240b0078,0xd20fc:0x0e20ccf6,0xd214c:0x24020024,0xd2154:0x24020078,0xd215c:0x24020012,0xd2194:0x0e20ccf6,0xd2198:0x00005821,0xd219c:0x24020043,0xd21a4:0x24020064,0xd21ac:0x2402001b,0xd21e4:0x0e20ccf6,0xd21e8:0x240b0062}
  assert all(word(p)==w for p,w in native_words.items())
  def bbox(q,x,y,w,h):
   yy,xx=np.where(q[y:y+h,x:x+w]!=0);return [int(xx.min()+x),int(yy.min()+y),int(xx.max()+x),int(yy.max()+y)]
  cells={'TOTAL':{'uv':[0,36,120,18],'bbox':bbox(b,0,36,120,18)},'COMBO':{'uv':[120,36,136,18],'bbox':bbox(b,120,36,136,18)},'DAÑO':{'uv':[98,67,100,27],'bbox':bbox(b,98,67,100,27)}}
  assert cells['TOTAL']['bbox'][2]<119 and cells['COMBO']['bbox'][0]>120 and cells['COMBO']['bbox'][2]<255
  p=raw.index(old);new=raw[:p]+good+raw[p+len(old):];assert dict(start(new))=={**m,'sys5.txp':good}
  fixed=exact_encode(blob,new);assert len(fixed)==n and dec(fixed)==new
  fix_vote.AA=AC
  rep=compose(v,[(o,fixed)],out);rep['A09AC_iso_sha256']=rep.pop('A09AA_iso_sha256')
  rep.update({'changed_member':PATH+'/sys5.txp','texture_A09AC_sha256':sha(old),'restored_texture_A09Z_sha256':sha(good),'changed_pixels':int(len(xx)),'changed_bbox':[3,36,252,53],'palette_identical':True,'native_sample_cells':cells,'EBOOT_and_other_START_and_ISO_members_unchanged':True,'DLC_changes':False,'runtime_certified':False})
  with out.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as nd:
   nv=Virtual(nd,s);assert nv.read(*t['/PSP_GAME/SYSDIR/EBOOT.BIN'])==e
   assert dict(start(dec(nv.read(o,n))))=={**m,'sys5.txp':good}
  (Path(__file__).resolve().parent/'QA_AD.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2)+'\n')
  print(json.dumps(rep,ensure_ascii=False,indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
