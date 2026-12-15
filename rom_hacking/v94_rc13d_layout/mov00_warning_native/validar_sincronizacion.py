#!/usr/bin/env python3
"""Validate marked MOV00 lyric timings and export a PSP-ready UTF-8 SRT.
Usage: python validar_sincronizacion.py letra_base.tsv marcas.tsv salida.srt
Input timings are seconds relative to the first video frame. Blank timings
require the explicit status OMITIDA. No estimated cues are added.
"""
import csv, sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
MIN=Decimal('5.9059')
MAX=Decimal('110.110')

def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def need(ok,msg):
    if not ok: raise ValueError(msg)
def stamp(s):
    n=int(s*1000); h,n=divmod(n,3600000); m,n=divmod(n,60000); sec,ms=divmod(n,1000)
    return f'{h:02}:{m:02}:{sec:02},{ms:03}'
def validate(base,marks):
    need([r['id'] for r in base]==[f'L{i:02}' for i in range(1,35)],'base lyrics IDs')
    need(len(marks)==34 and len({r['id'] for r in marks})==34,'34 unique marked IDs required')
    byid={r['id']:r for r in marks}; cues=[]
    for b in base:
        k=b['id']; need(k in byid,'missing '+k); r=byid[k]; status=r['estado']
        if status=='OMITIDA':
            need(not r['inicio_s'] and not r['fin_s'],k+' omitted with times');continue
        need(status=='MARCADA',k+' not classified')
        try: a,z=(Decimal(r[x]) for x in ('inicio_s','fin_s'))
        except InvalidOperation: raise ValueError(k+' invalid time')
        need(a.is_finite() and z.is_finite() and MIN<=a<z<=MAX,k+' invalid range')
        need(a==a.quantize(Decimal('.001')) and z==z.quantize(Decimal('.001')),k+' use milliseconds')
        t=b['subtitulo_es'].split(' / ');need(1<=len(t)<=2 and all(x.strip() for x in t),k+' invalid text')
        cues.append((a,z,k,t))
    need(cues,'no cues'); cues.sort()
    for x,y in zip(cues,cues[1:]): need(x[1]<=y[0],x[2]+' overlaps '+y[2])
    return cues

def main():
    need(len(sys.argv)==4,'usage: letra_base.tsv marcas.tsv salida.srt');base,marks,out=map(Path,sys.argv[1:]);need(not out.exists(),'output already exists')
    cues=validate(read(base),read(marks));out.write_text('\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(z)}\n'+ '\n'.join(t) for i,(a,z,_,t) in enumerate(cues,1))+'\n',encoding='utf-8')
    print(f'{len(cues)} cues exported; {34-len(cues)} explicitly omitted. Verify timing by listening before integration.')
if __name__=='__main__':main()
