#!/usr/bin/env python3
"""A09N: restore original Western nameplate lettering onto native JP atlas/palette, all variants."""
from scan_plates import *
import shutil,zipfile
BASE='48bf2d4642286f296d6a27ae0aa44f9e77a64f1ae0181d8e21928229210d357c'
JP='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
DLC='d11950a49e0f8ecb769793e465884fbab3c256207c33c6a25354db46236a05aa'
def key(d):return d['member'],d['block'],d['texture']
def bounding(mask,x,y):
 yy,xx=np.nonzero(mask)
 return [int(x+xx.min()),int(y+yy.min()),int(x+xx.max()+1),int(y+yy.max()+1)]
def paint(logic,original,us,p,s,box,sample,fg,sfg):
 x,y,w,h=box
 old=original[y:y+h,x:x+w];donor=us[y:y+h,x:x+w]
 oldrgb=p[old].astype(float);src=s[donor].astype(float)
 bg=original[y:y+h,sample];bgsrc=us[y:y+h,sample]
 tb=p[bg].astype(float);sb=s[bgsrc].astype(float)
 assert np.all(tb[:,3]==255) and np.all(sb[:,3]==255)
 # Contrast relative to the nameplate's native white paper color. Exact donor glyph geometry;
 # preserve destination colors and alpha rather than transplanting mismatched palette indices.
 def coverage(c,b,f):
  v=b[:,:3]-np.array(f);z=((b[:,None,:3]-c[:,:,:3])*v[:,None,:]).sum(-1)/(v*v).sum(-1)[:,None]
  return np.clip(z,0,1)*(c[:,:,3]==255)
 srcink=coverage(src,sb,sfg);jpink=coverage(oldrgb,tb,fg)
 # Clean left/right card interior. Opacity condition prevents edits to plate silhouette.
 mask=(srcink>.025)&(oldrgb[:,:,3]==255);remove=(jpink>.025)&(src[:,:,3]==255)
 # Use the shared native blank color under all original Japanese lettering.
 result=old.copy();result[remove]=np.broadcast_to(bg[:,None],old.shape)[remove]
 # Remap the actual American text ink into JP palette; no synthetic typography or scaling.
 color=(1-srcink[:,:,None])*tb[:,None,:3]+srcink[:,:,None]*np.array(fg)
 pal=p[:,:3].astype(float);dist=((color[:,:,None,:]-pal[None,None,:,:])**2).sum(-1);dist[:,:,p[:,3]!=255]=1e12
 q=dist.argmin(-1).astype(np.uint8);result[mask]=q[mask]
 logic[y:y+h,x:x+w]=result
 # Verify both original donor and resulting letter have matching interior core.
 new=p[result].astype(float);actual=coverage(new,tb,fg)
 core=(srcink>=.65)&(oldrgb[:,:,3]==255)
 assert int(core.sum())>150 and (actual[core]>.50).all(),(box,actual[core].min())
 assert ((actual[(srcink<.025)&remove])<.03).all()
 assert np.array_equal(new[:,:,3],oldrgb[:,:,3])
 return dict(box=box,source_ink_bbox=bounding(mask,x,y),source_dark_pixels=int(core.sum()),removed_pixels=int(remove.sum()),pixel_changes=int(np.count_nonzero(result!=old)))
def main():
 with open('A09M.iso','rb') as f,open('../JP.iso','rb') as j,open('US.iso','rb') as u,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m,mmap.mmap(j.fileno(),0,access=mmap.ACCESS_READ) as jm,mmap.mmap(u.fileno(),0,access=mmap.ACCESS_READ) as um:
  assert sha(jm)==JP and sha(m)==BASE
  a=list(scan(m,True));orig={key(d):d for d in scan(jm,True)};us={key(d):d for d in scan(um,True)}
  assert len(a)==len(orig)==len(us)==18 and set(orig)==set(us)=={key(d) for d in a}
  patches=[];rep=[];preview=Image.new('RGB',(640,79*18),(65,65,65));dr=ImageDraw.Draw(preview)
  for i,d in enumerate(a):
   k=key(d);o=orig[k];v=us[k];p=d['pal'];s=v['pal'];assert np.array_equal(p,o['pal'])
   assert d['rect']==v['rect']==o['rect'] and d['header']==v['header']==o['header']
   q=d['q'].copy();logical_d=logical(d).copy();original=logical(o);donor=logical(v);assert logical_d.shape==original.shape==donor.shape==(58,640)
   axel=d['header'] in (9309,9310,9311)
   left=not d['header']==9314
   fg=(71,76,72) if axel else (113,118,109);sfg=(117,103,86)
   y1=27 if axel else 28
   labels=[]
   if left:
    labels.append({'name':'Axel' if axel else 'Usagi',**paint(logical_d,original,donor,p,s,(49,9,85,y1-9),46,fg,sfg)})
   labels.append({'name':'Pleinair',**paint(logical_d,original,donor,p,s,(503,10,99 if not axel else 95,y1-10),599 if axel else 602,fg,sfg)})
   # Write exactly the two physical UV pieces. For linear 640-wide texture retain the full-width duplicate as well.
   rect=next(r for r in d['rect'] if r[6]==128 and 54<=r[7]<=60);dy=rect[5]-1
   q[:58,:512]=logical_d[:,:512];q[dy:dy+58,:128]=logical_d[:,512:]
   if d['w']==640:
    # Original linear texture carries a duplicated full-width right label. Apply same native logical pixels
    # only over that label, preserving every other column of the duplicate.
    rbox=labels[-1]['box'];xx,yy,ww,hh=rbox
    q[yy:yy+hh,xx+0:xx+ww]=logical_d[yy:yy+hh,xx:xx+ww]
   allowed=np.zeros(q.shape,bool)
   for z in labels:
    x,y,w,h=z['box'];allowed[y:y+h,x:min(x+w,512)]=1
    if x+w>512:allowed[dy+y:dy+y+h,max(0,x-512):x+w-512]=1
    if d['w']==640:allowed[y:y+h,x:x+w]=1
   assert np.array_equal(d['q'][~allowed],q[~allowed]),k
   assert np.array_equal(p[d['q']][:,:,3],p[q][:,:,3]),k
   new=sw(q,8) if d['flag'] else q.tobytes()
   assert len(new)==len(d['raw']) and np.array_equal(unsw(new,d['w'],d['h'],8) if d['flag'] else np.frombuffer(new,np.uint8).reshape(d['h'],d['w']),q)
   assert d['offset'] is not None and m[d['offset']:d['offset']+len(new)]==d['raw']
   assert new!=d['raw']
   patches.append((d['offset'],new));rep.append(dict(member=k[0],block=k[1],texture=k[2],native_id=d['header'],offset=d['offset'],size=len(new),before=sha(d['raw']),after=sha(new),previously_japanese=d['raw']==o['raw'],palette_sha256=sha(p.tobytes()),donor_sha256=sha(v['raw']),labels=labels,other_pixels_preserved=True))
   img=Image.fromarray(p[logical_d]);preview.paste(img,(0,i*79+20),img);dr.text((2,i*79),f"{k[0]} / {k[1]} / {d['header']}",fill='white')
  # Whole ISO proof: only the physical nameplate planes may differ, no code, other textures or offsets.
  patches.sort();assert all(x+len(z)<=y for (x,z),(y,_) in zip(patches,patches[1:]))
  out=P('A09N.iso');shutil.copyfile('A09M.iso',out)
  with out.open('r+b') as f:
   for x,b in patches:f.seek(x);f.write(b)
  with out.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as v:
   assert tree(v)==tree(m);last=0
   for x,b in patches:assert v[last:x]==m[last:x] and v[x:x+len(b)]==b;last=x+len(b)
   assert v[last:]==m[last:]
   result=sha(v)
  # Verify whether DLC A09M include any of the native news blocks, not simply similar text names.
  zp=next(P('inputs').glob('*.zip'));assert sha(zp.read_bytes())==DLC
  dlc=[];cache={}
  with zipfile.ZipFile(zp) as z:
   for name in z.namelist():
    if not name.endswith('.EDAT'):continue
    b=z.read(name);h=sha(b)
    if h not in cache:
     def check(container):
      matches=[]
      for n,v in container:
       if n.lower().endswith('.lzs'):
        try:v=dec(v)
        except (AssertionError,IndexError):continue
        if n.lower().startswith('start'):
         matches+=check(start(v));continue
       if n.lower().startswith('anm'):
        for _,_,_,hdr,tex,_,uv in blocks(v):
         if 9301<=hdr[0]<=9318:matches.append((n,hdr[0]))
      return matches
     cache[h]=check(nis(b))
    assert not cache[h],(name,cache[h])
    dlc.append(dict(file=name,sha256=h,news_blocks=cache[h]))
  assert len(dlc)==18
  preview.save('A09N_all_plates.png')
  qa=dict(base_sha256=BASE,target_sha256=result,iso_bytes=len(m),donor_iso_sha256=sha(um),atlases=rep,atlas_count=len(rep),previously_japanese=sum(x['previously_japanese'] for x in rep),names=sum(len(x['labels']) for x in rep),dlc_unchanged=dlc,all_other_iso_bytes_preserved=True,runtime_certified=False)
  P('QA_PRESENTERS.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False))
  print('PASS',result,len(rep),qa['previously_japanese'],qa['names'],len(dlc),flush=True)
if __name__=='__main__':main()
