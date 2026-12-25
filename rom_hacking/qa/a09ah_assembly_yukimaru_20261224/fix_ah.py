"""A09AH: native correction of supplied Spanish translation, no generated artwork.
Only known ISO extents changed. Requires exact JP source and A09AG patch.
"""
from reflow_ag import *
import native_b as nb
from probe_more import encode
import numpy as np
from scipy.ndimage import label, distance_transform_edt
import fix_vote as base
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
AG='7749f0c07102ab52877152c367561e5a399d9ed7cd9c08d73eba4b5eab5cb282'
base.AA='83ccd6f099cb2bb18d89444ac08e7a5fb1df125f39ff4b9bdaa19099b49cad3a'

def vote(blob):
 raw=nb.dec(blob);a=nb.atlas(raw,0,0);assert a['hdr'][0]==9003 and (a['w'],a['h'],a['nb'])==(256,256,4)
 q=nb.unsw(a['raw'],256,256,4);orig=q.copy();o=struct.unpack_from('<9I',raw,40)
 uv={i:r[4:] for i,r in a['uv']}; assert uv[11]==(0,88,88,80) and uv[12]==(0,0,88,88) and uv[13]==(88,88,88,80)
 # Manual native cuts: source strokes are taken from the existing Spanish lettering.
 # All repeated characters reuse precisely the same indexed pixels. No new font,
 # texture, palette, or generative image is introduced.
 cuts={'A':(12,0,28),'P':(11,19,35),'R':(11,35,52),'O':(12,56,85),'B':(11,71,88),
       'D':(12,30,56),'E':(13,15,28),'C':(13,28,44),'H':(13,44,59),'Z':(13,74,88)}
 glyph={}
 for c,(tile,l,r) in cuts.items():
  x,y,w,h=uv[tile];top=25 if tile==12 else 21
  m=orig[y+top:y+top+37,x+l:x+r].copy()
  # Discard barely visible residual anti-alias pixels from adjacent glyph at cut.
  # Use original solid extent to crop, retaining one native edge column if present.
  cc,n=label(m>=13,structure=np.ones((3,3),int));assert n>0
  sizes=np.bincount(cc.ravel());sizes[0]=0;core=cc==sizes.argmax()
  m[distance_transform_edt(~core)>1.5]=0
  ys,xs=np.where(core);assert len(xs)>0
  l=max(0,int(xs.min())-1);r=min(m.shape[1],int(xs.max())+2);m=m[:,l:r]
  # nearest native index sampling, identical 37px height and 13px advance shape.
  glyph[c]=m[:,np.minimum(m.shape[1]-1,((np.arange(13)+.5)*m.shape[1]/13).astype(int))]
  assert glyph[c].shape==(37,13) and np.max(glyph[c])<=15
 words={11:'APROB',12:'ADO',13:'RECHAZ'};bounds={}
 for i,word in words.items():
  x,y,w,h=uv[i];top=25 if i==12 else 21;length=15*len(word)-2;assert length<=w
  q[y:y+h,x:x+w]=0
  for j,c in enumerate(word):q[y+top:y+top+37,x+15*j:x+15*j+13]=glyph[c]
  bounds[i]=(0,length)
  for j in range(len(word)-1):assert not q[y:y+h,x+j*15+13:x+j*15+15].any()
 out=bytearray(raw);out[a['o']:a['o']+len(a['raw'])]=nb.sw(q,4)
 # Position both strips around the exact common 2px native letter gap.
 # Vertical scale and animation timings stay untouched; use one common horizontal scale factor. A shared anchor is derived from
 # the final 150% scale, separately for the two word lengths.
 changes=[]
 for i in range(187):
  t=struct.unpack_from('<6H',raw,16+o[2]+i*12)
  if t[2] not in words:continue
  u,ind=t[2],t[3];p=16+o[6]+16*ind
  x,y,px,py,sx,sy,angle,flags=struct.unpack_from('<8h',raw,p)
  assert px==44 and sx==sy and angle==flags==0
  prefix=13 if u==13 or (u==12 and ind>=62) else 11
  # Both tiles have their left edge at 0; pivot x=44. Stable seam centers word.
  stable=round(150*1.25)/100;lw=bounds[prefix][1]*stable;rw=bounds[12][1]*stable
  seam=(lw-rw)/2
  # 2 px of native atlas gap becomes 2*sx/100 screen units.
  nxscale=round(sx*1.25);gap=2*nxscale/100
  if u==12:nx=round(seam+gap/2+px*nxscale/100)
  else:nx=round(seam-gap/2-(bounds[u][1]-px)*nxscale/100)
  struct.pack_into('<h',out,p,nx);struct.pack_into('<h',out,p+8,nxscale);changes.append({'transform':ind,'uv':u,'x_before':x,'x_after':nx,'scale_x':nxscale,'scale_y':sy})
 assert len(changes)==32
 outside=np.ones_like(q,dtype=bool)
 for i in words:
  x,y,w,h=uv[i];outside[y:y+h,x:x+w]=False
 assert np.array_equal(q[outside],orig[outside])
 assert nb.atlas(out,0,0)['pals']==a['pals'] and nb.atlas(out,0,0)['uv']==a['uv']
 # Verify shared glyphs and stable word spacing independently.
 return base.exact_encode(blob,bytes(out)),{'transforms':changes,'widths':{str(k):v[1] for k,v in bounds.items()},'glyph_width':13,'glyph_height':37,'native_gap':2,'palette_unchanged':True,'atlas_outside_three_tiles_unchanged':True}

def bank_to_inline(t):
 out=bytearray();i=0
 while i<len(t):
  if t[i]<128:out.extend(encode(chr(t[i])));i+=1
  else:assert t[i]==0xf0 and t[i+1] in inv;out.extend(t[i:i+2]);i+=2
 return bytes(out)

def fix_talk(b,e,fn,ft):
 rs=recs(b);ev,rb=rs[922];assert ev==602
 groups0=[(r,p,end) for r,p,end in groups(rb) if r[0].start()==1599];assert len(groups0)==1
 rows,pg,end=groups0[0];assert pg==(3,1) and end==b'\x02'
 cls=[classify(e,m[0][1:-1]) for m in rows];assert [i for k,i,t in cls]==[1257,710,6482,1727]
 src=[bank_to_inline(t) for k,i,t in cls];dst=wrap(e,fn,ft,'inline',src)
 assert dst and len(dst)==4 and b'\xf0\xbb'.join(src)==b'\xf0\xbb'.join(dst)
 widths=[getw(e,fn,ft,'inline',x) for x in dst];assert max(widths)<=320
 a,z=rows[0].start(),rows[-1].end()
 rep=b''.join(b'\x01'+x+b'\0'+(b'\x02' if j==2 else b'') for j,x in enumerate(dst))
 new=rb[:a]+rep+rb[z:]
 # Rebuild record pointers only; preserve every other record and every control.
 h=8+len(rs)*32;head=bytearray(b[:h]);body=bytearray(b[h:h+struct.unpack_from('<I',b,8)[0]])
 for j,(evt,record) in enumerate(rs):
  struct.pack_into('<I',head,8+32*j,len(body));body+=new if j==922 else record
 out=bytes(head+body);rr=recs(out);assert len(rr)==len(rs)
 assert all(x==y for i,(x,y) in enumerate(zip(rr,rs)) if i!=922)
 assert rr[922]==(ev,new) and new[:a]==rb[:a] and new[a+len(rep):]==rb[z:]
 return out,{'table':'talk06_jp.dat','record':922,'event':ev,'previous_slots':[i for k,i,t in cls],'inline_widths':widths,'rows':list(map(decode,dst)),'all_words_preserved':True,'other_records_unchanged':True,'pages':[3,1]}

def fix_label(db,e):
 assert struct.unpack_from('<II',db)==(1105,1105);ls=db[8:].split(b'\0\0');assert ls[575]==b'Enemigos derrotados'
 old=awidth(e,ls[575]);ls[575]=b'Enem. derrot.';new=awidth(e,ls[575]);assert new<old
 out=db[:8]+b'\0\0'.join(ls);out=out.ljust(len(db),b'\0')
 assert len(out)==len(db) and out[8:].split(b'\0\0')[:1105]==ls[:1105]
 return out,{'record':575,'before_px':old,'after_px':new,'other_entries_unchanged':True}

def main(src,ag,out):
 with src.open('rb') as f,ag.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  assert base.sha(s)==JP and base.sha(d)==AG
  v=Virtual(d,s);tree=v.tree();p=lambda n:'/PSP_GAME/'+('SYSDIR/' if n=='EBOOT.BIN' else 'USRDIR/')+n
  read=lambda n:v.read(*tree[p(n)])
  e=read('EBOOT.BIN');raw=dec(read('START_JP.LZS'));st=dict(start(raw));sc=read('SCRIPTPACK.DAT');a=read('ANMPACK.DAT');ap=dict(nis(a))
  changed=[];report={}
  db,report['assembly_label']=fix_label(st['InProgramTxtDB.dat'],e)
  nr=replace_start(raw,'InProgramTxtDB.dat',db)
  print('Compressing START',flush=True)
  newstart=base.exact_encode(read('START_JP.LZS'),nr)
  newtalk,report['yukimaru']=fix_talk(dict(nis(sc))['talk06_jp.dat'],e,st['fontB.fnt'],st['fontB.ftd'])
  newsc=repack_nis(sc,{'talk06_jp.dat':newtalk})
  print('Native voting lettering',flush=True)
  nv,report['vote']=vote(ap['anm9003.lzs'])
  assert a.count(ap['anm9003.lzs'])==1;off=a.index(ap['anm9003.lzs'])
  assert dict(nis(a[:off]+nv+a[off+len(nv):]))=={**ap,'anm9003.lzs':nv}
  for name,old,new in [('START_JP.LZS',read('START_JP.LZS'),newstart),('SCRIPTPACK.DAT',sc,newsc)]:
   assert len(old)==len(new)
   changed.append((tree[p(name)][0],new))
  changed.append((tree[p('ANMPACK.DAT')][0]+off,nv))
  print('Compose cumulative xdelta',flush=True)
  result=base.compose(v,changed,out);result['A09AG_iso_sha256']=result.pop('A09AA_iso_sha256')
  result.update(report);result['audio_eboot_and_other_members_unchanged']=True;result['zombie_runtime_pending']=True;result['runtime_certified']=False
  out.with_suffix('.qa.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
  print(json.dumps(result,indent=2,ensure_ascii=False),flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
