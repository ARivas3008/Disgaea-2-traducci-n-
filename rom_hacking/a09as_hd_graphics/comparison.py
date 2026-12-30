from PIL import Image,ImageDraw
from pathlib import Path
p=Path('hd')
rows=[('ASAMBLEA OSCURA',['asamblea']),('APROBADO',['voto_APROB','voto_ADO']),('RECHAZADO',['voto_RECHAZ','voto_ADO']),('A FAVOR / EN CONTRA',['A_FAVOR_96','EN_CONTRA_128']),('CULPABLE',['culpable']),('NIVEL / AVISOS',['nivel','aviso_144','aviso_192']),('DIFICULTAD',['dificultad_DIFI','dificultad_CUL','dificultad_TAD'])]
im=Image.new('RGB',(736,600),'#3c3434');d=ImageDraw.Draw(im)
d.text((12,6),'A09AR',fill='white');d.text((380,6),'A09AS (atlas, no captura)',fill='white');y=27
for label,parts in rows:
 d.text((12,y),label,fill='#e7cba1');y+=13
 for i,t in enumerate(['before','after']):
  x=12+368*i
  images=[]
  for part in parts:
   a=Image.open(p/f'{part}_{t}_native.png').convert('RGBA')
   if 'voto_' in part or 'dificultad_' in part:a=a.crop(a.getbbox())
   images.append(a)
  scale=min(1.55,350/sum(a.width for a in images),61/max(a.height for a in images))
  for a in images:
   a=a.resize((round(a.width*scale),round(a.height*scale)),Image.Resampling.NEAREST);im.paste(a,(x,y+(61-a.height)//2),a);x+=a.width+2
 y+=68
im.save('hd/comparison.png')
