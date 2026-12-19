import sys,mmap,struct,re,json,collections
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P.parent/'a09e'),str(P.parent/'a09f'),str(P.parent/'a09f_audit')]
from audit_regressions import iso_files,db_records,members,lzs
from native_b import nis
from fit import width
def text(s):
 d={0x40:'á',0x41:'é',0x42:'í',0x43:'ó',0x44:'ú',0x45:'ü',0x46:'Á',0x47:'É',0x48:'Í',0x49:'Ó',0x4a:'ñ',0x4b:'Ñ',0xbb:' ',0xa8:'.'}
 return re.sub(rb'\xf0([\x40-\x5b])',lambda m:d.get(m[1][0],'?').encode(),s).decode('utf-8','replace')
def f0dec(s):
 d={0x40:'á',0x41:'é',0x42:'í',0x43:'ó',0x44:'ú',0x4a:'ñ',0xbb:' ',0xa8:'.'}
 return ''.join(chr(x-64) if 0x81<=x<=0x9a else chr(x-5) if 0x66<=x<=0x7f else d.get(x,'?') for x in s[1::2])
PATS=re.compile(r'Extra Gain|Magichange|Geo(?:panel|símbolo|efecto| Panel| Symbol| Effect)|panel(?:es)? (?:geo|de color)|cartel(?:es)?|Bonificaci[oó]n|Gu[ií]a de (?:lucha|combate)|Lista de premios|premios|habilidades especiales|t[eé]cnicas especiales|t[eé]cnicas espec\.|Puntos de habilidad|poder m[aá]gico|puntos de vida|\b(?:HP|SP|HIT|SPD|ATK|LV|COUNTER|JM|NEXT)\b',re.I)
def main():
 with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  fs=iso_files(m);eo,el=fs['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=m[eo:eo+el]
  for k,(o,n) in fs.items():
   if k.endswith('START_JP.LZS') or k.endswith('START_VM_JP.LZS'):
    for name,b in members(lzs(m[o:o+n])):
     if name=='InProgramTxtDB.dat':
      for i,v in enumerate(db_records(b)):
       s=text(v)
       if PATS.search(s):print('DB',i,width(e,v),s)
     elif name.startswith('talk'):
      for mt in re.finditer(rb'(?:\xf0[\x40-\xff]){3,}',b):
       s=f0dec(mt[0])
       if PATS.search(s):print(name,hex(mt.start()),s)
   elif k.endswith('SCRIPTPACK.DAT'):
    for name,b in nis(m[o:o+n]):
     if not name.startswith('talk'):continue
     for mt in re.finditer(rb'(?:\xf0[\x40-\xff]){3,}',b):
      s=f0dec(mt[0])
      if PATS.search(s):print(name,hex(mt.start()),s)
if __name__=='__main__':main()
