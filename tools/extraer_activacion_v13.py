#!/usr/bin/env python3
"""V13: reproducible native table extraction, Japanese PSP revision. No ROM edits."""
import argparse, csv, hashlib, struct
from pathlib import Path
from collections import Counter, defaultdict

def iso_file(path, name):
    with path.open('rb') as f:
        f.seek(32768); p=f.read(2048)
        assert p[:7]==b'\x01CD001\x01'
        def read(r):
            f.seek(struct.unpack_from('<I',r,2)[0]*2048)
            return f.read(struct.unpack_from('<I',r,10)[0])
        cur=p[156:190]
        for target in ('PSP_GAME','USRDIR',name):
            d=read(cur); i=0; found=None
            while i<len(d):
                n=d[i]
                if not n: i=(i//2048+1)*2048; continue
                r=d[i:i+n]; i+=n
                if r[33:33+r[32]].decode('ascii','replace').split(';')[0]==target: found=r; break
            if found is None: raise ValueError(target)
            cur=found
        return read(cur)

def unpack(b):
    assert b[:8]==b'NISPACK\0'
    files={}
    for i in range(struct.unpack_from('<I',b,12)[0]):
        p=16+i*44; name=b[p:p+32].split(b'\0')[0].decode('ascii')
        off,size=struct.unpack_from('<II',b,p+32); assert off+size<=len(b) and name not in files
        files[name]=b[off:off+size]
    return files

def lzs(b):
    size=struct.unpack_from('<I',b,4)[0]; marker=b[12]; out=bytearray(); i=16
    while i<len(b):
        c=b[i]; i+=1
        if c!=marker: out.append(c); continue
        d=b[i]; i+=1
        if d==marker: out.append(marker); continue
        if d>marker:d-=1
        n=b[i]; i+=1
        assert 0<d<=len(out)
        for _ in range(n): out.append(out[-d])
    assert len(out)==size
    return out

def records(name,b):
    n,m=struct.unpack_from('<II',b); base=8+32*n; assert n==m and base<=len(b)
    rr=[struct.unpack_from('<III10H',b,8+32*i) for i in range(n)]
    for i,(rel,ev,secondary,na,nb,*v) in enumerate(rr):
        a,bb=v[:na],v[4:4+nb]; off=base+rel; end=base+rr[i+1][0] if i+1<n else len(b)
        assert 0<=na<=4 and 0<=nb<=4 and base<=off<=end<=len(b)
        assert not any(v[na:4]+v[4+nb:]) and not set(a)&set(bb) and 0 not in a+bb
        d=b[off:end]; lead=tail=call=''
        if len(d)>=3 and d[0] in (9,10):lead=f'{d[0]:02X}:{int.from_bytes(d[1:3],"little")}'
        if len(d)>=4 and d[-4] in (9,10) and d[-1]==255:tail=f'{d[-4]:02X}:{int.from_bytes(d[-3:-1],"little")}'
        if len(d)>=5 and d[-5]==12 and d[-1]==255:call=str(int.from_bytes(d[-4:-1],'little'))
        elif len(d)>=9 and d[-9]==12 and d[-5:]==b'\xff\x0b\x00\x00\x00':call=str(int.from_bytes(d[-8:-5],'little'))
        yield dict(archivo=name,registro=i,evento=ev,clave_secundaria=secondary,offset=f'0x{off:X}',bytes=end-off,lista_A=','.join(map(str,a)),lista_B=','.join(map(str,bb)),regla_candidata=' Y '.join([f'F{x}=1' for x in a]+[f'F{x}=0' for x in bb]) or 'SIN_FILTRO_LOCAL',op09_0A_inicio=lead,op09_0A_final=tail,op0C_final_candidato=call,sha256_bloque=hashlib.sha256(d).hexdigest())

def write(p,rows):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('iso',type=Path);p.add_argument('salida',type=Path);p.add_argument('--v12',type=Path);a=p.parse_args();a.salida.mkdir(parents=True,exist_ok=True)
    pack=iso_file(a.iso,'SCRIPTPACK.DAT'); start=iso_file(a.iso,'START_JP.LZS')
    assert hashlib.sha256(pack).hexdigest()=='9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812'
    assert hashlib.sha256(start).hexdigest()=='16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18'
    files=unpack(pack); raw=lzs(start); files['talk00.dat']=raw[0x842F30:0x842F30+282832]
    rows=[r for name,b in sorted(files.items()) if name.startswith('talk') and name.endswith('.dat') for r in records(name,b)]
    write(a.salida/'ACTIVACION_NATIVA_V13.tsv',rows)
    print(len(rows),sum(r['regla_candidata']!='SIN_FILTRO_LOCAL' for r in rows))
    if a.v12:
        lookup={(r['archivo'],r['registro'],r['evento'],int(r['offset'],16)):r for r in rows}; result=[]
        with a.v12.open(encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f,delimiter='\t'):
                m=None if r['seccion'].startswith('DLC') else lookup.get((r['archivo'],int(r['registro']),int(r['evento']),int(r['offset'],16)))
                result.append(dict(seccion=r['seccion'],archivo=r['archivo'],registro=r['registro'],evento=r['evento'],offset=r['offset'],linea_jp=r['linea_jp'],estado='DLC_NO_VERIFICADO' if r['seccion'].startswith('DLC') else 'COINCIDENCIA_EXACTA' if m else 'SIN_COINCIDENCIA',lista_A=m['lista_A'] if m else '',lista_B=m['lista_B'] if m else '',regla_candidata=m['regla_candidata'] if m else 'NO_DETERMINADA'))
        write(a.salida/'ACTIVACION_GUION_V12.tsv',result)
        print(Counter(r['estado'] for r in result))
if __name__=='__main__':main()
