import sys,json,pathlib,collections
P=pathlib.Path;HERE=P(__file__).resolve().parent;RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11j'))
import audit_dialogues as j
FALSE={'Conviene usar con ellos objetos especiales para senadores','Las condiciones son las siguientes','Hay tres tipos','Pero presta atención a lo siguiente','Pero debes estar preparado','Magichange ofrece tres ventajas','Es una técnica práctica','Recuerda bien esta secuencia','Hay cinco tipos','Hay seis rangos','La magia se divide en cuatro elementos','Mas deben estar preparados'}
def run(iso,scope,old,output):
    ks={x['key'][1]:x['key'] for x in scope['entries'] if not x['menu_candidate']}
    cuts={tuple(x['key']):x for x in old}
    for line in (HERE/'CUTS.tsv').read_text().splitlines():
        ev,i,markers=line.split('\t');k=tuple(ks[ev]);row=cuts.setdefault(k,{'key':list(k),'cuts':{}});row['cuts'][i]=markers.split('|')
    original=j.np.es_turns
    try:
        j.np.es_turns=lambda t,n,known:original(t,n,known-FALSE)
        q=j.audit(iso,scope,list(cuts.values()))
    finally:j.np.es_turns=original
    output.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print(q['counts'],q['blocked'],q['physical_copies'])
if __name__=='__main__':
    run(P(sys.argv[1]),json.load(open(sys.argv[2])),json.load(open(sys.argv[3])),P(sys.argv[4]))
