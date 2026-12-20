#!/usr/bin/env python3
"""Native edit from the supplied regional PNG (no synthesized artwork)."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import struct
P=Path(__file__).resolve().parent
FONT='/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-BoldOblique.otf'
TITLE='Días del héroe oscuro'
def subtitle(w=122,h=14):
 s=4
 font=ImageFont.truetype(FONT,56)
 bounds=font.getbbox(TITLE,stroke_width=5)
 im=Image.new('RGBA',(bounds[2]-bounds[0]+4,bounds[3]-bounds[1]+4))
 d=ImageDraw.Draw(im);o=(2-bounds[0],2-bounds[1])
 d.text(o,TITLE,font=font,fill=(255,218,120,255),stroke_width=5,stroke_fill=(30,16,9,255))
 d.text(o,TITLE,font=font,fill=(255,221,131,255),stroke_width=1,stroke_fill=(230,168,70,255))
 return im.resize((w,h),Image.Resampling.LANCZOS)
def logo():
 im=Image.open(P/'USA_PIC0.PNG').convert('RGBA')
 # Only the English subtitle strip, below the original wordmark, is cleared.
 im.paste((0,0,0,0),(185,145,290,165))
 sub=subtitle(126,15)
 im.alpha_composite(sub,(177,147))
 return im
def main():
 im=logo();im.save(P/'PIC0_ES.PNG',optimize=True)
 box=im.getbbox();icon=Image.new('RGB',(144,80),'black')
 crop=im.crop(box);crop.thumbnail((142,75),Image.Resampling.LANCZOS)
 icon.paste(crop,((144-crop.width)//2,(80-crop.height)//2),crop);icon.save(P/'ICON0_ES.PNG',optimize=True)
 s=bytearray((P/'PARAM.SFO').read_bytes());_,_,ko,do,n=struct.unpack_from('<5I',s);found=0
 for i in range(n):
  o=20+16*i;k,fmt,length,cap,pos=struct.unpack_from('<HHIII',s,o)
  key=s[ko+k:s.index(0,ko+k)].decode()
  if key=='TITLE':
   t=('Disgaea 2: '+TITLE).encode()+b'\0';assert fmt==0x204 and len(t)<=cap
   s[do+pos:do+pos+cap]=t.ljust(cap,b'\0');struct.pack_into('<I',s,o+4,len(t));found+=1
 assert found==1;(P/'PARAM_ES.SFO').write_bytes(s)
if __name__=='__main__':main()
