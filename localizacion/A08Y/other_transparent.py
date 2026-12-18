"""Edit the three verified text-only atlases in their original sprite rectangles."""
import sys,json,mmap
from pathlib import Path
import numpy as np
from PIL import Image
import geography as geo
P=Path(__file__).resolve().parent
geo.FONT='/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-BoldOblique.otf'
geo.SIZE=17;geo.SCALE_X=1.0
def main(iso):
 l=json.loads((P/'anm_info.json').read_text());reports=[]
 with open(iso,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  for a in l:
   aid=a['id']
   if aid not in (223,535,536):continue
   if aid==223:lines=a['texto_es'].split(' / ')
   else:
    lines=a['texto_es'].splitlines()
    if aid==536:lines=lines[:7]+lines[7].split(' / ')+lines[8:]
   uv=[r[4:] for i,r in a['rect'] if r[-1]]
   assert len(uv)==len(lines),(aid,lines,uv)
   off=a['plane_offset'];w=a['w'];h=a['h'];nb=a['nb'];pal=np.frombuffer(m[a['pal_offsets'][0]:a['pal_offsets'][0]+64],np.uint8).reshape(16,4)
   raw=m[off:off+w*h//2];q=geo.unsw(raw,w,h,nb);original=q.copy();assert geo.sw(original,nb)==raw
   permitted=np.zeros(q.shape,bool);ed=[]
   for t,(x,y,rw,rh) in zip(lines,uv):
    old=q[y:y+rh,x:x+rw].copy();allowed=np.unique(old)
    patch,bbox=geo.paint(t,rw,rh,pal,allowed,[(1,1,1),(1,1,1),(255,255,255)]);q[y:y+rh,x:x+rw]=patch;permitted[y:y+rh,x:x+rw]=True;ed.append(dict(text=t,uv=[x,y,rw,rh],bbox=bbox))
   assert np.array_equal(q[~permitted],original[~permitted]);new=geo.sw(q,nb);assert np.array_equal(geo.unsw(new,w,h,nb),q)
   # find exact duplicates only when their texture descriptor and palette agree;
   # these text-only planes have one matching occurrence each in ANMPACK.
   found=[];st=579371008
   while True:
    p=m.find(raw,st,579371008+68324111)
    if p<0:break
    found.append(p);st=p+len(raw)
   prefix=off-a['block_offset'];assert all(m[p-prefix:p]==m[off-prefix:off] for p in found),(aid,found)
   for p in found:(P/f'other_{p}.bin').write_bytes(new)
   Image.fromarray(pal[q]).save(P/f'Atlas{aid}_preview.png')
   reports.append(dict(id=aid,offset=off,duplicates=found,before=geo.sha(raw),after=geo.sha(new),palette=geo.sha(pal.tobytes()),edits=ed,changed_pixels=int(np.count_nonzero(original!=q))))
 (P/'other_report.json').write_text(json.dumps(dict(font=Path(geo.FONT).name,font_sha256=geo.sha(Path(geo.FONT).read_bytes()),size=geo.SIZE,horizontal_scale=geo.SCALE_X,atlases=reports),indent=2,ensure_ascii=False))
if __name__=='__main__':main(sys.argv[1])
