"""A09S: baseline correction of the user's added F0 FontB accents."""
from pathlib import Path
import sys, struct, hashlib, json, mmap
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'a09q_work'))
from probe import Virtual,dec,start
from native_b import decode
import build_delta as base
import numpy as np
sha=lambda b:hashlib.sha256(b).hexdigest()
R_PATCH='9f058fdc653feda109b5fe391164259852c27977803f85b27baca5f93238720e'
R_ISO='1cf8f86c80d8e08e26686ad515f50e1bbdbf281eeecb36f61659f8fe6f143c11'
SITE=0x088a7f78
CAVE=0x08d40704
RET=0x088a7f80
CODES={x<<8|0xf0 for x in (0x45,0x46,0x47,0x48,0x49,0x4b,0x4d)}
def I(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def R(rs,rt,rd,sa,fn):return rs<<21|rt<<16|rd<<11|sa<<6|fn
def J(dst):return 0x08000000|(dst>>2&0x3ffffff)
def hook():
 w=[I(35,16,7,8),I(37,16,2,0),I(12,2,3,255),I(14,3,3,0xf0),
    I(5,3,0,10),R(0,2,2,8,2),I(9,2,3,-0x45),I(11,3,3,5),
    I(5,3,0,5),I(14,2,3,0x4b),I(4,3,0,3),I(14,2,3,0x4d),
    I(5,3,0,2),0,I(9,7,7,-1),J(RET),0]
 return struct.pack('<17I',*w)
def simulate(code,y):
 ws=struct.unpack('<17I',hook());r=[0]*32;r[16]=0x1000;pc=0;pending=None
 while 0<=pc<len(ws):
  w=ws[pc];op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;sa=w>>6&31;fn=w&63;u=w&65535;s=u-(65536 if u&32768 else 0);target=None
  if op==35:assert (rs,s)==(16,8);r[rt]=y&0xffffffff
  elif op==37:assert (rs,s)==(16,0);r[rt]=code
  elif op==12:r[rt]=r[rs]&u
  elif op==14:r[rt]=r[rs]^u
  elif op==9:r[rt]=(r[rs]+s)&0xffffffff
  elif op==11:r[rt]=int(r[rs]<(s&0xffffffff))
  elif op==0:
   if w:assert fn==2;r[rd]=r[rt]>>sa
  elif op in (4,5):target=pc+1+s if (r[rs]==r[rt])==(op==4) else None
  elif op==2:assert (w&0x3ffffff)*4==RET;target=len(ws)
  else:raise ValueError(hex(w))
  r[0]=0
  if pending is not None:
   assert target is None
   pc=pending;pending=None
  else:pc+=1;pending=target
 return r[7] if r[7]<0x80000000 else r[7]-0x100000000
def verify_glyphs(v,t):
 a,n=t['/PSP_GAME/USRDIR/START_JP.LZS'];s=dict(start(dec(v.read(a,n))))
 pages=[decode(s[n],True)[1] for n in ('FontB0000.txp','FontB0001.txp')]
 rows=[]
 for letter,plain,trail in zip('ÁÉÍÓÚÑÜ','AEIOUNU',(0x45,0x46,0x47,0x48,0x49,0x4b,0x4d)):
  g=struct.unpack_from('<H',s['fontB.fnt'],2*(0x2360+trail))[0];p=struct.unpack_from('<H',s['fontB.fnt'],2*(ord(plain)-31))[0]
  def tile(g):
   page,i=divmod(g,1296);y,x=divmod(i,36);return pages[page][14*y:14*y+14,14*x:14*x+14]
  gt,pt=tile(g),tile(p);assert np.array_equal(gt[2:14],pt[1:13]);assert gt[:2].any()
  rows.append({'character':letter,'glyph':g,'native_body_identical':True,'old_baseline':13,'adjusted_baseline_1x':12,'glyph_shift_y':-1})
 return rows
def main():
 root=H.parent;delta=root/'deliverables'/'Disgaea2_A09R_PARCIAL_ACUMULATIVO_JP_ES.xdelta';dest=root/'deliverables'/'Disgaea2_A09S_PARCIAL_ACUMULATIVO_JP_ES.xdelta';src=root/'a09q_work'/'source.iso'
 for code in range(65536):assert simulate(code,200)==200-(code in CODES),(hex(code),simulate(code,200))
 for code in CODES:
  for y in (-40,0,1,272,32767):assert simulate(code,y)==y-1
 with delta.open('rb') as f,src.open('rb') as j,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as d,mmap.mmap(j.fileno(),0,access=mmap.ACCESS_READ) as s:
  assert sha(d)==R_PATCH and sha(s)==base.JP_SHA
  v=Virtual(d,s);t=v.tree();a,n=t['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=v.read(a,n);q=bytearray(e)
  rows=verify_glyphs(v,t)
  assert struct.unpack_from('<I',e,28)[0]==0x38cc00 and struct.unpack_from('<H',e,44)[0]==5
  ph=0x38cc20;old=struct.unpack_from('<8I',e,ph)
  assert old==(1,0x189580,0x8d3f800,0,0xf04,0xf04,7,16)
  c=old[1]+old[4];code=hook();assert c==0x18a484 and len(code)==68
  assert e[c:c+68].hex()=='000000000000000000000000010000005400000000408008e0121600b08e180000b853000700000010000000010000008095180000f8d30800000000040f0000040f0000'
  assert CAVE==old[2]+old[5] and CAVE+len(code)<0x8d40800 and c+len(code)<0x18a4d0
  struct.pack_into('<II',q,ph+16,old[4]+len(code),old[5]+len(code));q[c:c+len(code)]=code
  site=SITE-0x8804000+0x54;assert e[site:site+8]==bytes.fromhex('0800078e0c00088e')
  struct.pack_into('<I',q,site,J(CAVE))
  spans=[(a+ph+16,bytes(q[ph+16:ph+24])),(a+c,code),(a+site,q[site:site+4])]
  base.BASE_SHA=R_ISO
  report=base.compose_target(v,spans,dest)
  report.update({'scope':'FontB accent baseline correction only; preserves A09R DLC data and other ISO edits','glyphs':rows,'mips_all_65536_codepoints_verified':True,'non_target_codepoints_unchanged':65529,'calls_before':hex(SITE),'hook_va':hex(CAVE),'hook_return':hex(RET),'font_assets_changed':False,'dlc_update_needed':False,'runtime_certified':False,'sound_certified':False,'hud_certified':False})
  with dest.open('rb') as g,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as x:
   w=Virtual(x,s);cur=0
   for pos,b in sorted(spans)+[(v.size,b'')]:
    for i in range(cur,pos,4<<20):assert w.read(i,min(pos-i,4<<20))==v.read(i,min(pos-i,4<<20))
    assert w.read(pos,len(b))==b;cur=pos+len(b)
  report['outside_declared_ranges_equal']=True
  (H/'QA_FONT_BASELINE.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
  print('PASS',report['patch_sha256'],report['target_sha256'],flush=True)
if __name__=='__main__':main()
