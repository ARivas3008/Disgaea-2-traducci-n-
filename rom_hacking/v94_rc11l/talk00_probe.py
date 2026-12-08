"""Original TALK00-only diagnostic. No installation and no runtime certification."""
import collections, hashlib, json, pathlib, sys, types
P=pathlib.Path; HERE=P(__file__).resolve().parent; RH=HERE.parent
sys.path.insert(0,str(RH/'v94_rc11j'))
import audit_dialogues as j
STATIC={1622,1644,1590,1624,1662,1667,1604,1638,1606,1632,1630,1657,1578,1634,1671,1582,1669,1588,1659,1652,1650,1463,1465,1466,1462,1464,1467,1468,1470,1469,969,1386,1250}
DYNAMIC={907,*range(1032,1056),*range(1080,1104),*range(1128,1152)}
def audit(iso):
    ac=j.ac;np=j.np;need=j.need
    need(ac.fsha(iso)==ac.ISO,'original hash')
    m=np.pinned(RH.parent/'script/master/GAME_SCRIPT_MASTER.json',np.MASTER_BLOB)
    es={(s['id'],*e[:4]):e for s in m['narrative']['sections'] for e in s['entries'] if not s['id'].startswith('DLC') and e[1]=='talk00.dat' and int(e[2]) in STATIC|DYNAMIC}
    need(len(es)==106 and len(STATIC)==33 and len(DYNAMIC)==73,'scope')
    raw,ph,sh=ac.unpack_talks(iso);rs=ac.records(raw['talk00.dat']);dyn=[];counts=collections.Counter();serial=[]
    for k,e in sorted(es.items(),key=lambda x:int(x[0][3])):
        i=int(k[3]);ev,o,b=rs[i];need((ev,o)==(int(k[1]),int(k[4],16)),'identity')
        if i not in DYNAMIC:continue
        marks=[];row_info=[]
        for a,z,t in np.native_rows(b):
            pos=a+1;tokens=[]
            for c in t:
                cb=c.encode('cp932');need(b[pos:pos+len(cb)]==cb,'row bytes')
                if c in j.mass.DYN:marks.append((c,pos,cb.hex()));tokens.append(c)
                pos+=len(cb)
            if tokens:row_info.append(dict(offset=a,markers=''.join(tokens),source_row_bytes=z-a))
        seq=''.join(x[0] for x in marks);need(seq==''.join(c for c in e[6] if c in j.mass.DYN)==''.join(c for c in e[7] if c in j.mass.DYN),'dynamic order')
        counts.update(seq);serial.append(f'{ev}|{i}|{hex(o).upper()}|{ac.sha(b)}|'+','.join(f'{c}:{p}:{hx}' for c,p,hx in marks))
        dyn.append(dict(key=list(k),sha256=ac.sha(b),markers=marks,rows=row_info,state='bound_not_installed'))
    digest=ac.sha('\n'.join(serial).encode());need(digest=='590149f8b284bbc2b3486bd3a9adefd1ea921773cd5c819b1d5893dafb9816fc','dynamic digest')
    need(counts=={'＃':97,'＄':72,'§':72},'token inventory')
    # Execute same original compiler for the 33 static keys, allowing TALK00
    # in a diagnostic only. Source text and physical owner checks remain intact.
    source=(RH/'v94_rc11j/audit_dialogues.py').read_text();old="need(len(selected)==151,'scope count')";new="need(len(selected)==33,'scope count')";need(source.count(old)==1,'source guard');source=source.replace(old,new)
    old="need(all(n!='talk00.dat' for n,i,v in copies[b]),'TALK00 alias');";need(source.count(old)==1,'alias guard');source=source.replace(old,'')
    mod=types.ModuleType('talk00_diagnostic');mod.__file__=str(RH/'v94_rc11j/audit_dialogues.py');exec(compile(source,mod.__file__,'exec'),mod.__dict__)
    scope={'entries':[dict(key=list(k),menu_candidate=False) for k in es if int(k[3]) in STATIC]}
    q=mod.audit(iso,scope,[])
    return dict(static=q,dynamic=dyn,dynamic_counts=dict(counts),dynamic_digest=digest,talk00_original_bytes=len(raw['talk00.dat']),installed=0,runtime_certified=False,release_allowed=False)
if __name__=='__main__':
    q=audit(P(sys.argv[1]));P(sys.argv[2]).write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print(q['static']['counts'],q['static']['blocked'],q['static']['physical_copies'],q['static']['growth_by_member'],q['dynamic_counts'])
