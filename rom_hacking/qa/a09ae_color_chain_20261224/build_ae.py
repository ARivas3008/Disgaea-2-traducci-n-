"""A09AE: relocate native CADENA and recompose DE COLOR from previously approved indexed pixels."""
import sys,mmap,json,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ac_work'))
from probe import Virtual
from native_b import start,dec,decode,sw
from fix_vote import exact_encode,compose,sha
import fix_vote
import numpy as np
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
AD='cdf262bb19f50e54f5b28f7f98f59eefad40e8699b433f99ae3843fb569a36e1'
AD_PATCH='d4016793001c38af612bac46a08b5c12ef46489c84dcbca24a9ac808b3c3f799'
O_PATCH='2f30069290082aefb0afb56511f3aa6e7e82fa35995a8ae4edc88566449a4221'
TEX_AD='2dac7db640d3e6547c9c679ac3b077a025d12d04061c6c2fc87223ea83986a8c'
TEX_O='502289190b1d89ddd10aad604c36859726171da134cc02040f2af0d0e3568935'
PATH='/PSP_GAME/USRDIR/START_VM_JP.LZS'
EBOOT='/PSP_GAME/SYSDIR/EBOOT.BIN'
def main(src,base,old,out):
 with src.open('rb') as f,base.open('rb') as g,old.open('rb') as z,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d,mmap.mmap(z.fileno(),0,access=mmap.ACCESS_READ) as zd:
  assert sha(s)==JP and sha(d)==AD_PATCH and sha(zd)==O_PATCH
  v=Virtual(d,s);zo=Virtual(zd,s);t=v.tree();o,n=t[PATH]
  blob=v.read(o,n);raw=dec(blob);m=dict(start(raw));b=m['state2.txp'];oldtex=dict(start(dec(zo.read(*zo.tree()[PATH]))))['state2.txp']
  assert sha(b)==TEX_AD and sha(oldtex)==TEX_O and raw.count(b)==1
  _,a,p=decode(oldtex,True,pal=6);_,q,c=decode(b,True,pal=6)
  assert a.shape==q.shape==(256,512) and oldtex[:-65536]==b[:-65536]
  q=q.copy();before=q.copy()
  q[216:256,261:373]=0;q[216:256,262:372]=a[216:256,401:511]
  q[216:256,400:512]=0
  idx=lambda w,n:np.minimum(w-1,((np.arange(n)+.5)*w/n).astype(int))
  de=a[216:256,437:472][:,idx(35,26)];color=a[216:256,261:370][:,idx(109,79)]
  q[216:256,402:428]=de;q[216:256,431:510]=color
  newtex=b[:-65536]+sw(q,4)
  assert len(newtex)==len(b) and newtex[:-65536]==b[:-65536]
  _,qq,cc=decode(newtex,True,pal=6);assert np.array_equal(q,qq) and np.array_equal(c,cc)
  mask=np.zeros_like(q,dtype=bool);mask[216:256,261:373]=True;mask[216:256,400:512]=True;assert np.array_equal(q[~mask],before[~mask])
  e=v.read(*t[EBOOT])
  expected=(0x240200d8,0xafa20000,0x24020070,0xafa20004,0x24020028,0xafa20008,0x24020006,0xafa2000c,0x24020008,0x3c0408cd,0x3c050897,0xafa20010,0x24846ee0,0x24a53ee4)
  assert struct.unpack_from('<14I',e,0xd6edc)==expected and struct.unpack_from('<14I',e,0xd6f30)==expected
  assert struct.unpack_from('<7I',e,0xd6edc+56)==(0x2406000a,0x24070005,0x3408d903,0x24090038,0x240a0014,0x0e20ccf6,0x240b0105)
  assert struct.unpack_from('<7I',e,0xd6f30+56)==(0x2406019e,0x240700f5,0x3408d903,0x24090038,0x240a0014,0x0e20ccf6,0x240b0190)
  pos=raw.index(b);new=raw[:pos]+newtex+raw[pos+len(b):];assert dict(start(new))=={**m,'state2.txp':newtex}
  fixed=exact_encode(blob,new);assert dec(fixed)==new
  fix_vote.AA=AD
  rep=compose(v,[(o,fixed)],out);rep['A09AD_iso_sha256']=rep.pop('A09AA_iso_sha256')
  with out.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as nd:
   nv=Virtual(nd,s);assert nv.read(*t[EBOOT])==e
   a2=dict(start(dec(nv.read(o,n))));assert a2=={**m,'state2.txp':newtex}
   assert sha(a2['sys5.txp'])=='dc466cb9443b8ee70610f34fca04a99c64215a9ee840561a3d78302aef69b369'
  def bbox(x,y,w,h):
   yy,xx=np.where(q[y:y+h,x:x+w]!=0);return [int(xx.min()+x),int(yy.min()+y),int(xx.max()+x),int(yy.max()+y)]
  rep.update({'changed_member':PATH+'/state2.txp','base_state2_sha256':sha(b),'new_state2_sha256':sha(newtex),'left':{'text':'CADENA','uv':[261,216,112,40],'dest':[10,5,56,20],'bbox':bbox(261,216,112,40),'source':'A09O exact pixels of CADENA'},'right':{'text':'DE COLOR','uv':[400,216,112,40],'dest':[414,245,56,20],'bbox':bbox(400,216,112,40),'source':'A09O D/E and COLOR pixels, horizontally condensed; same height'},'changed_pixels':int(np.count_nonzero(before!=q)),'all_16_palettes_identical':True,'outside_two_cells_identical':True,'EBOOT_and_other_START_and_ISO_members_unchanged':True,'DLC_changes':False,'runtime_certified':False})
  (Path(__file__).resolve().parent/'QA_AE.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False)+'\n');print(json.dumps(rep,indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
