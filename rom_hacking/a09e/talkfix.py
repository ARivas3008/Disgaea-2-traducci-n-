"""Rebuild native 32-byte talk entry offset tables, preserving metadata/actions."""
import struct,re
def enc(s):
    special={'á':0x40,'é':0x41,'í':0x42,'ó':0x43,'ú':0x44,'ñ':0x4a,' ':0xbb,'.':0xa8}
    return b''.join(bytes((0xf0, special[c] if c in special else ord(c)+64 if 'A'<=c<='Z' else ord(c)+5)) for c in s)
def fix_talk(b):
    count,dup=struct.unpack_from('<II',b)
    assert count==dup and 0<count<20000
    base=8+count*32;head=bytearray(b[:base]);payload=bytearray()
    offsets=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(count)]+[len(b)-base]
    assert offsets[0]==0 and all(a<=z for a,z in zip(offsets,offsets[1:]))
    choices=stats=menus=0
    for i,(a,z) in enumerate(zip(offsets,offsets[1:])):
        raw=b[base+a:base+z]
        # Match precisely the option command and terminating NUL. Keep its event id.
        old=enc('Aprender técnicas espec.')+b'\0';new=enc('Aprender técnicas especiales')+b'\0'
        choices+=raw.count(old);raw=raw.replace(old,new)
        # Explicit old menu name in the battle guide; use DB115/172 visible label.
        old=enc('Tabla de bonificaciones');new=enc('Bonificaciones')
        menus+=raw.count(old);raw=raw.replace(old,new)
        # Only text runs; uppercase F0 glyph siglas, bounded by punctuation/space.
        def stat(m):
            nonlocal stats
            run=m[0];vals=run[1::2];out=bytearray(run)
            for old,new in [('HP','PV'),('SP','PH'),('ATK','ATQ'),('HIT','PRE'),('SPD','VEL')]:
                x=enc(old)[1::2];y=enc(new)
                for mt in re.finditer(rb'(?<![\x66-\x7f\x81-\x9a])'+re.escape(x)+rb'(?![\x66-\x7f\x81-\x9a])',vals):
                    p=mt.start()*2;out[p:p+len(y)]=y;stats+=1
            return bytes(out)
        raw=re.sub(rb'(?:\xf0[\x40-\xff])+',stat,raw)
        struct.pack_into('<I',head,8+i*32,len(payload));payload.extend(raw)
    result=bytes(head+payload)
    # Structural verification: original metadata stays byte-identical.
    for i in range(count):assert result[12+i*32:40+i*32]==b[12+i*32:40+i*32]
    return result,{'choices':choices,'stat_tokens':stats,'menu_references':menus,'entries':count,'size_before':len(b),'size_after':len(result)}
def scriptpack_changes(b):
    assert b[:8]==b'NISPACK\0'
    n=struct.unpack_from('<I',b,12)[0];desc=[]
    for i in range(n):
        t=16+i*44;name=b[t:t+32].split(b'\0')[0].decode();o,z=struct.unpack_from('<II',b,t+32);desc.append((t,name,o,z))
    output=[];report={}
    for t,name,o,z in desc:
        if not name.startswith('talk'):continue
        new,qa=fix_talk(b[o:o+z])
        if new==b[o:o+z]:continue
        end=min((x for _,_,x,_ in desc if x>o),default=len(b))
        assert len(new)<=end-o,(name,len(new),end-o)
        output.extend([(t+36,struct.pack('<I',len(new))),(o,new)])
        report[name]=qa
    return output,report
