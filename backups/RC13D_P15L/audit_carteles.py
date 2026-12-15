#!/usr/bin/env python3
"""Inventario de llamadas directas de cinco constructores de carteles, P15K exacta.
Las proximidades de IDs y los inmediatos son pistas, no prueba de flujo de datos.
No exporta texto ni recursos comerciales.
"""
import argparse, csv, hashlib, json, pathlib, struct
EXPECTED="c5fa5e4112621572ac666ff8ece98f6b1142b4305e12465cc590da5a19fb8245"
ELF_SHA="9d06ae819b5d920fcc162e6bc17c1baaa4e84cfee6f85dfb14cf52356c775df9"
ELF_OFF=859052032
ELF_SIZE=3713152
BIAS=0x08803fac
TEXT_START=0x08804000
TEXT_END=0x08964a98
FAMILIES=[[143291212,"waku_principal"],[143292112,"waku_variante_8px"],[143293024,"waku_variante_3_piezas"],[143293420,"hud_08cd6dc8"],[143293584,"hud_08cd6dc8_variante"]]
KNOWN={143399452:"Cartel superior de ataque: magic.dat, buffer 08cd717c",143450284:"Panel de habilidad/objetivo: requiere verificación de pantalla",143501140:"Aviso de alcance, rama A",143697032:"Bonificación de combo",143753356:"Cabecera dinámica de tienda",143791336:"Ayuda musical: helper P15K"}
REGS=["zero","at","v0","v1","a0","a1","a2","a3","t0","t1","t2","t3","t4","t5","t6","t7","s0","s1","s2","s3","s4","s5","s6","s7","t8","t9","k0","k1","gp","sp","fp","ra"]
def need(ok,msg):
    if not ok:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("iso",type=pathlib.Path);p.add_argument("tsv",type=pathlib.Path)
    a=p.parse_args()
    need(not a.tsv.exists(),"output already exists")
    with a.iso.open("rb") as f:
        h=hashlib.sha256()
        while b:=f.read(8<<20):h.update(b)
        need(h.hexdigest()==EXPECTED,"exact P15K ISO required")
        f.seek(ELF_OFF);elf=f.read(ELF_SIZE)
    need(hashlib.sha256(elf).hexdigest()==ELF_SHA,"ELF SHA")
    def u(v):return struct.unpack_from("<I",elf,v-BIAS)[0]
    def calls(t):
        w=0x0c000000|((t>>2)&0x3ffffff)
        return [v for v in range(TEXT_START,TEXT_END,4) if u(v)==w]
    def dbid(v):
        for a in (v+4,v-4):
            w=u(a)
            if w>>26 in (9,13) and (w>>21)&31==0 and (w>>16)&31==4 and w&65535<1105:
                return w&65535
        return None
    lookup=[(v,dbid(v)) for v in calls(0x08912158)]
    records=[]
    for target,fam in FAMILIES:
        for call in calls(target):
            near=[(f"0x{v:08x}",i) for v,i in lookup if abs(v-call)<=128 and i is not None]
            args={}
            for v in range(call-32,call+8,4):
                w=u(v)
                if w>>26 in (9,13) and (w>>21)&31==0 and (w>>16)&31 in (4,5,6,7,8,9):
                    args[REGS[(w>>16)&31]]=(w&65535)-(65536 if w>>26==9 and w&32768 else 0)
            records.append((call,target,fam,KNOWN.get(call,"sin clasificar: necesita trazado de contexto"),near,args))
    need(len(records)==367,"call count")
    with a.tsv.open("w",encoding="utf-8-sig",newline="") as f:
        out=csv.writer(f,delimiter="\t")
        out.writerow(["llamada_va","constructor_va","familia","contexto","lookup_DB_en_ventana_128_bytes_no_prueba_de_flujo","inmediatos_locales_no_prueba_de_flujo"])
        for v,t,fam,ctx,near,args in sorted(records):
            out.writerow([f"0x{v:08x}",f"0x{t:08x}",fam,ctx,json.dumps(near,ensure_ascii=False),json.dumps(args)])
    print("367 llamadas directas a cinco constructores; contexto por confirmar individualmente.")
if __name__=="__main__":main()
