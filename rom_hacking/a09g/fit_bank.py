#!/usr/bin/env python3
"""Conservatively rephrase 14 unguarded over-width bank strings.
No abbreviation and no font scaling; retain every control code and slot size."""
import sys,mmap,hashlib,struct,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P.parent/'a09e'),str(P.parent/'a09f'),str(P.parent/'a09f_audit')]
from audit_regressions import iso_files
from fit import width
B=0x18f000
M={
1094:'Refuerza mucho a los monstruos de todo el mundo demoníaco',
1125:'Los Shura revelan su poder real (se sella al iniciar otro ciclo)',
1341:'y combaten por orden del Tribunal Demoníaco para expiar sus delitos.',
1386:'Vienen de Paddle, aldea helada de montaña habitada solo por mujeres.',
1425:'sus aptitudes en vida, aunque su poder es limitado: fueron humanos.',
1428:'Linaje exclusivamente femenino que con su belleza hechiza',
1499:'los más longevos se hicieron gigantes por la bendición de la tierra.',
1505:'Demonios superiores que aman la destrucción y el caos. Desde siempre',
1512:'cuyos miembros rivalizan en poder con una deidad demoníaca.',
1518:'de combate ha aumentado mucho. Su inteligencia ha disminuido,',
1552:'Una historia edificante de antigua tradición en el mundo demoníaco',
1556:'Técnica Magichange: |Desata poder oscuro y asesta golpes sucesivos',
1578:'Asagi lo pide. Volverá a ser monstruo (unidad distinta de la humana).',
1581:'La Fuerza de Defensa de la Tierra propone rescatar al héroe terrestre.',
}
# Game's single-byte text encoding, with explicit two-byte accented glyphs.
def enc(s):
 d={'á':0x40,'é':0x41,'í':0x42,'ó':0x43,'ú':0x44,'ñ':0x4a}
 return b''.join(bytes([0xf0,d[c]]) if c in d else c.encode('ascii') for c in s)
def main():
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  o,n=iso_files(m)['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=m[o:o+n]
  edits=json.loads((P/'edits.json').read_text());patches=json.loads((P/'patches.json').read_text());rows=[]
  for i,t in M.items():
   off=B+i*112;v=e[off:off+112];old=v.split(b'\0')[0]
   assert not any(v[len(old):]),i
   assert width(e,old)>426
   new=enc(t)
   if i==1552:
    assert old[:2]==b'\x83\xc5';new=old[:2]+new
   if i==1556:
    assert b'\x83\xce' in old;new=new.replace(b'|',b'\x83\xce')
   w=width(e,new);print(i,width(e,old),w,t)
   assert w<=426 and len(new)<112,(i,w,len(new))
   at=o+off;name=f'patch_{at}.bin';(P/name).write_bytes(new.ljust(112,b'\0'));patches.append([at,name])
   rows.append(dict(id=i,before_width=width(e,old),after_width=w,text=t,control_preserved=i in (1552,1556)))
  edits['widths']={'count':len(rows),'native_maximum':426,'entries':rows,'note':'unchanged width helper: IDs 1094+ outside table and fixed slot, no cached width affected'}
  (P/'edits.json').write_text(json.dumps(edits,indent=2,ensure_ascii=False));(P/'patches.json').write_text(json.dumps(patches))
if __name__=='__main__':main()
