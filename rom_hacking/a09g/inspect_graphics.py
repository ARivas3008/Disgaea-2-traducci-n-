import sys,mmap,struct,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'a09e'))
from native_b import dec,nis,start,atlas,unsw,decode
from audit_regressions import iso_files
P=Path(__file__).resolve().parent/'inspect'
def sheet(imgs,path,cols=5,cell=(220,140)):
 for k in range(0,len(imgs),cols*8):
  chunk=imgs[k:k+cols*8];out=Image.new('RGB',(cols*cell[0],((len(chunk)+cols-1)//cols)*cell[1]),'#30343d'); d=ImageDraw.Draw(out)
  for i,(label,im) in enumerate(chunk):
   x=(i%cols)*cell[0];y=(i//cols)*cell[1];im=im.copy();im.thumbnail((cell[0]-8,cell[1]-20),Image.Resampling.NEAREST);out.paste(im,(x+(cell[0]-im.width)//2,y+4),im);d.text((x+4,y+cell[1]-15),label,fill='white')
  out.save(P/f'{path}_{k//(cols*8):02}.png')
def main():
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  fs=iso_files(m)
  alltex=[]; allanm=[]; regular=[]; large=[]; data=[]
  for file,(o,n) in fs.items():
   if not file.endswith(('/START_JP.LZS','/START_VM_JP.LZS','/START_VM2_JP.LZS','/TXPPACK.DAT','/ANMPACK.DAT','/SHORTANIMEPACK.DAT')):continue
   b=m[o:o+n];isstart='START_' in file
   for name,v in (start(dec(b)) if isstart else nis(b)):
    if name.endswith('.lzs'):v=dec(v)
    tag=file.rsplit('/',1)[-1]+':'+name
    if name.endswith('.txp'):
     try:
      im,_,_=decode(v,True);im=Image.fromarray(im)
      if im.width<16 or im.height<8:continue
      alltex.append((name,im))
      if any(x in name for x in ('bg121','bg621','bg312','bg313','bg813','tcg0003','sys2','sys5','state2','number','item','waku','wbg','bg001','title')):
       im.save(P/(name+'.png'))
     except Exception as e:print(tag,e)
    elif name.startswith('anm'):
     pos=16;bi=0
     while pos+56<=len(v):
      size=struct.unpack_from('<I',v,pos)[0]
      if size<56 or pos+size>len(v):break
      b2=v[pos+4:pos+size];offs=struct.unpack_from('<9I',b2,20)
      try:tex=list(struct.iter_unpack('<IHHBBBB',b2[offs[4]-4:offs[5]-4]))
      except:break
      for ti,t in enumerate(tex):
       _,w,h,nb,*_=t
       if w<64 or h<32 or nb not in (4,8):continue
       try:
        a=atlas(v,bi,ti);pp=a['paloffs'][0];p=np.frombuffer(v[pp:pp+4*(1<<nb)],np.uint8).reshape(-1,4);q=unsw(a['raw'],w,h,nb);im=Image.fromarray(p[q]);label=f'{name}/{bi}/{ti}';data.append((tag,bi,ti,w,h,nb,len(a['uv'])))
        if isstart:regular.append((label,im))
        elif w>=256 and h>=128:large.append((label,im))
       except:pass
      pos+=size;bi+=1
  sheet(alltex,'txp')
  sheet(regular,'start')
  sheet(large,'large',cols=6,cell=(185,115))
  (P/'index.json').write_text(json.dumps(data))
  print('TXP',len(alltex),'START ANM',len(regular),'LARGE EXTERNAL',len(large),'TOTAL ANM',len(data))
if __name__=='__main__':main()
