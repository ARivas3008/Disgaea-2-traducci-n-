#!/usr/bin/env python3
"""Apply A09E terminology to the user's 18 already-localized A09D DLCs.
No commercial content bundled. Requires exact existing A09D EDAT variants."""
from pathlib import Path
import sys,struct,json,hashlib
from audit_regressions import db_records,scan,STAT,TOKEN
from lzs_core import dec,start,lzs_replay
def sha(b):return hashlib.sha256(b).hexdigest()
def change_member(name,b):
    out=bytearray(b)
    if name=='InProgramTxtDB.dat':
        p=8
        for row in db_records(b):
            new=TOKEN.sub(lambda m:STAT[m[0]],row);out[p:p+len(row)]=new;p+=len(row)+2
    elif name in ('HABIT.dat','charhelp.dat','mitem.dat','magic.dat'):
        for record in scan(name,b)['candidates']:
            for t in record['tokens']:
                p=int(t['at'],16);a=t['before'].encode();z=STAT[a];assert b[p:p+len(a)]==a;out[p:p+len(a)]=z
    return bytes(out)
def transform(b):
    assert b.startswith(b'NISPACK\0')
    n=struct.unpack_from('<I',b,12)[0]
    found=[16+44*i for i in range(n) if b[16+44*i:48+44*i].split(b'\0')[0]==b'start_jp.lzs'];assert len(found)==1
    t=found[0];o,z=struct.unpack_from('<II',b,t+32);assert o+z==len(b)
    s=b[o:];raw=dec(s);target=bytearray(raw);p=16+32*struct.unpack_from('<I',raw)[0]
    changed=[]
    for name,m in start(raw):
        m2=change_member(name,m);assert len(m2)==len(m)
        if m2!=m:changed.append(name);target[p:p+len(m)]=m2
        p+=len(m)
    assert p==len(raw)
    new=lzs_replay(s,bytes(target));assert dec(new)==target
    out=bytearray(b[:o]);struct.pack_into('<I',out,t+36,len(new));out.extend(new)
    return bytes(out),changed
def main():
    src,dest=map(Path,sys.argv[1:3]);manifest_path=Path(__file__).with_name('dlc_input_manifest.json')
    expected=json.loads(manifest_path.read_text());dest.mkdir(exist_ok=False)
    cache={};report={}
    for i in range(18):
        name=f'DL_JP_{i:02d}.EDAT';b=(src/name).read_bytes();key=sha(b);assert expected[name]==key
        if key not in cache:cache[key]=transform(b)
        new,changed=cache[key];(dest/name).write_bytes(new)
        assert (dest/name).read_bytes()==new
        report[name]={'before':key,'after':sha(new),'changed_members':changed}
    if (src/'PARAM.PBP').exists():(dest/'PARAM.PBP').write_bytes((src/'PARAM.PBP').read_bytes())
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
