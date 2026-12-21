#!/usr/bin/env python3
"""A09O — native indexed nameplate correction per Spanish TALK master."""
from scan_plates import *
import shutil
BASE='bc1726cb707999ec2d9dcdac92f3cacdb278537838d9b95cced67000cec1936f'
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
MASTER='864a239afcd362c7add47dd773ced943882a22ad'
BOX=(49,9,85,19)
SAMPLE=46
FG=np.array([113,118,109])
def key(d):return d['member'],d['block'],d['texture']
def coverage(q,p,x,y,w,h,sample):
 bg=p[q[y:y+h,sample]].astype(float);c=p[q[y:y+h,x:x+w]].astype(float)
 v=bg[:,:3]-FG
 k=((bg[:,None,:3]-c[:,:,:3])*v[:,None,:]).sum(-1)/(v*v).sum(-1)[:,None]
 return np.clip(k,0,1)*(c[:,:,3]==255)
def unskew(a,slope):
 return np.stack([np.interp(np.arange(a.shape[1])+slope*(i-10),np.arange(a.shape[1]),row,left=0,right=0) for i,row in enumerate(a)])
def mask(rows):
 vals={' ':0,'.':.2,':':.5,'+':.78,'#':1.}
 assert len(set(map(len,rows)))==1
 return np.array([[vals[p] for p in r] for r in rows])
def glyphs(q,p):
 # Original nameplates have opposite perspective shears. Recover the exact
 # native e/n and i dot, then place in left plate orientation at native height.
 right=unskew(coverage(q,p,500,10,103,18,602),.27)
 left=unskew(coverage(q,p,45,9,90,19,46),-.25)
 e=right[6:18,32:46];n=right[6:18,52:67]
 # C, o and j do not occur as complete letters in these native plaques.
 # Edit the raster at its original pixel grid: o follows native e's bowl,
 # C follows the U's cap height and heavy curved stroke, j uses i's dot
 # plus a hand-edited descender. No new font or image generator.
 C=mask([
 '    .+#####+.  ',
 '  .##########: ',
 ' .############:',
 ' +####+::+####:',
 '.####:     ... ',
 ':####.         ',
 '+####          ',
 '#####          ',
 '#####          ',
 '+####          ',
 ':####.         ',
 '.#####.    ... ',
 ' +#####+::####:',
 ' .############:',
 '  .##########: ',
 '    .+#####+.  ',
 ])
 o=mask([
 '    .+##+.  ',
 '  .########.',
 ' .##########',
 ' +####::####',
 ' ####. .####',
 ' ####   ####',
 ' ####   ####',
 ' ####. .####',
 ' +####::####',
 ' .##########',
 '  .########.',
 '    .+##+.  ',
 ])
 # j: native i dot, body copied from i tail's stroke, edited hook.
 j=np.zeros((19,7));j[:5,2:7]=left[:5,73:78]
 j[6:16,2:7]=left[6:16,73:78]
 j[16:19]=mask([' +#####','######:','+####: '])
 # Assemble uppercase C + native x-height o n e j o; baseline row 15.
 def place(a,y):
  v=np.zeros((19,a.shape[1]));v[y:y+len(a)]=a;return v
 gs=[place(np.delete(C,7,axis=0),1),place(o,4),place(n,4),place(e,4),j,place(o,4)]
 width=sum(g.shape[1] for g in gs)+len(gs)-1
 upright=np.zeros((19,width));x=0
 for g in gs:upright[:,x:x+g.shape[1]]=g;x+=g.shape[1]+1
 # Shift columns by geometric left-plate perspective, no vertical resizing.
 out=np.zeros((19,85));center=(85-width)/2
 for y,row in enumerate(upright):
  xpos=np.arange(width)+center+.25*(10-y)
  out[y]=np.interp(np.arange(85),xpos,row,left=0,right=0)
 return out
def main():
 with open('A09N.iso','rb') as f,open('../JP.iso','rb') as jf,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m,mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ) as jm:
  assert sha(m)==BASE and sha(jm)==JP
  ds=list(scan(m,True));orig={key(d):d for d in scan(jm,True)}
  assert len(ds)==len(orig)==18 and set(orig)=={key(d) for d in ds}
  # Use original A09N artwork from the common Usagi/Pleinair plaque as
  # letterform donor, and preserve each target palette independently.
  donor=ds[0];ink=glyphs(logical(donor),donor['pal'])
  patches=[];report=[];preview=Image.new('RGB',(640,79*18),(65,65,65));draw=ImageDraw.Draw(preview)
  for i,d in enumerate(ds):
   k=key(d);p=d['pal'];q=d['q'].copy();old=logical(d);dest=old.copy()
   change=d['header'] not in (9309,9310,9311,9314)
   x,y,w,h=BOX
   if change:
    o=orig[k];assert np.array_equal(p,o['pal'])
    original=logical(o)
    bg=original[y:y+h,SAMPLE];bg_rgb=p[bg].astype(float)
    region=old[y:y+h,x:x+w];rgba=p[region]
    oldink=coverage(old,p,x,y,w,h,SAMPLE)
    # Remove existing Latin ink, retain paper/background and all transparency.
    remove=oldink>.025
    res=region.copy();res[remove]=np.broadcast_to(bg[:,None],region.shape)[remove]
    active=ink>.025
    assert np.all(rgba[:,:,3][active|remove]==255)
    colors=(1-ink[:,:,None])*bg_rgb[:,None,:3]+ink[:,:,None]*FG
    distance=((colors[:,:,None,:]-p[None,None,:,:3].astype(float))**2).sum(-1)
    distance[:,:,p[:,3]!=255]=1e12
    indices=distance.argmin(-1).astype(np.uint8)
    res[active]=indices[active];dest[y:y+h,x:x+w]=res
    assert np.array_equal(p[res][:,:,3],rgba[:,:,3])
    q[y:y+h,x:x+w]=res
    allowed=np.zeros(q.shape,bool);allowed[y:y+h,x:x+w]=1
    assert np.array_equal(d['q'][~allowed],q[~allowed])
    assert np.array_equal(p[d['q']][:,:,3],p[q][:,:,3])
    new=sw(q,8) if d['flag'] else q.tobytes()
    assert len(new)==len(d['raw']) and new!=d['raw'] and np.array_equal(unsw(new,d['w'],d['h'],8) if d['flag'] else np.frombuffer(new,np.uint8).reshape(d['h'],d['w']),q)
    assert d['offset'] is not None and m[d['offset']:d['offset']+len(new)]==d['raw']
    patches.append((d['offset'],new))
    report.append(dict(member=k[0],block=k[1],native_id=d['header'],old='Usagi',new='Conejo',box=BOX,offset=d['offset'],plane_size=len(new),pixel_changes=int(np.count_nonzero(q!=d['q'])),before=sha(d['raw']),after=sha(new),palette_sha256=sha(p.tobytes()),outside_roi_identical=True))
   img=Image.fromarray(p[dest]);preview.paste(img,(0,i*79+20),img);draw.text((2,i*79),f'{k[0]} / {d["header"]}',fill='white')
  assert len(patches)==13,len(patches)
  patches.sort();out=P('A09O.iso');shutil.copyfile('A09N.iso',out)
  with out.open('r+b') as f:
   for x,b in patches:f.seek(x);f.write(b)
  with out.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as v:
   assert tree(v)==tree(m);last=0
   for x,b in patches:assert v[last:x]==m[last:x] and v[x:x+len(b)]==b;last=x+len(b)
   assert v[last:]==m[last:];result=sha(v)
   new={key(d):d for d in scan(v,True)}
   for d in ds:
    z=new[key(d)];assert np.array_equal(d['pal'],z['pal']) and d['rect']==z['rect']
    if d['header'] not in (9309,9310,9311,9314):
     assert np.array_equal(logical(z)[:,134:],logical(d)[:,134:])
     assert np.array_equal(logical(z)[:,:49],logical(d)[:,:49])
    else:assert z['raw']==d['raw']
  preview.save('A09O_all_plates.png')
  qa=dict(master_path='translation/es/DISGAEA2_Game_Script_ES_DLC.txt',master_blob_sha=MASTER,master_speaker='Señor Conejo',plate='Conejo',base_sha256=BASE,target_sha256=result,iso_bytes=len(m),atlas_count=18,corrected=report,unchanged_atlases=5,all_other_iso_bytes_preserved=True,runtime_certified=False)
  P('QA_CONEJO.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False));print('PASS',len(patches),result,flush=True)
if __name__=='__main__':main()
