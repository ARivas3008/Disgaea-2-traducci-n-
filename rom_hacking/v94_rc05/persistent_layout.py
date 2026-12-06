"""RC05: permanent on-disk layout, using RC04 font metrics. Diagnostic only until renderer and row bounds are certified."""
import argparse,hashlib,json,struct,string
from pathlib import Path

def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def font_codec(fnt,ftd):
    need(sha(fnt)=='6e369bd16085fc03caae0a2c0f9a4d25295ca7acfb2e202206d1e8543abd6a89','RC04 FNT mismatch')
    need(sha(ftd)=='93c34ea362c9db7b3be4651d814c08cf054ad92e3666a9d3c7eb60687fafa3a5','RC04 FTD mismatch')
    codes={}
    for i,c in enumerate(string.printable[:95]):
        if 32<=ord(c)<=126:
            t=0x5c+i;codes[c]=t+(t>=0x7f)
    codes.update({c:0x40+i for i,c in enumerate('áéíóúÁÉÍÓÚñÑüÜäàìùāō')})
    codes.update({c:0x54+i for i,c in enumerate('¡¿«»º—·–')})
    def val(b,c):return struct.unpack_from('<H',b,2*(0x2360+codes[c]))[0]
    def advance(c):
        need(c in codes and val(fnt,c)!=0 and val(ftd,c)>>8<15,'Unmapped glyph: '+c)
        return 15-(val(ftd,c)>>8)
    def encode(s):
        for c in s:advance(c)
        return b''.join(bytes((0xf0,codes[c])) for c in s)
    return advance,encode

def paginate(text,width,row_bytes,advance,encode):
    need(width>0 and row_bytes>1 and text and all(text.split(' ')) and not any(c in text for c in '\r\n\0＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×'),'Unsupported dialogue/control')
    def fits(s):return sum(map(advance,s))<=width and len(encode(s))+1<=row_bytes
    lines=[];line=''
    for word in text.split(' '):
        need(fits(word),'Indivisible word exceeds native bounds')
        candidate=line+' '+word if line else word
        if fits(candidate):line=candidate
        else:lines.append(line);line=word
    lines.append(line)
    need(' '.join(lines)==text and all(fits(s) for s in lines),'Text/bounds mismatch')
    for a,b in zip(lines,lines[1:]):need(not fits(a+' '+b.split(' ')[0]),'Premature line break')
    return [lines[i:i+3] for i in range(0,len(lines),3)]

GROUPS=[(85,117,2,'—Oye, ¿de verdad vas a hacerlo?'),(140,212,3,'No hace falta todo esto. Con que yo encuentre al rey demonio Zenon, basta.'),(248,330,2,'¡De eso nada! Por más que lo hemos buscado, no hemos dado con él. Ya no nos queda otro remedio.')]

def build(pack,fnt,ftd,width,row_bytes):
    need(sha(pack)=='9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812','Wrong original SCRIPTPACK')
    advance,encode=font_codec(fnt,ftd)
    t=1468;o,z=struct.unpack_from('<II',pack,t+32);need(o+z==len(pack) and pack[t:t+32].split(b'\0')[0]==b'talk01_jp.dat','TALK location')
    talk=pack[o:];n=struct.unpack_from('<I',talk)[0];base=8+32*n
    offsets=[base+struct.unpack_from('<I',talk,8+32*i)[0] for i in range(n)]+[len(talk)]
    records=[talk[offsets[i]:offsets[i+1]] for i in range(n)];old=records[920]
    need(sha(old)=='9e4557f3ce1a57b0d696047b7eaddf44b06c479016471430830fe2bc0e5653b7','Original record mismatch')
    report=[];new=old;changes=[]
    for s,e,term,text in GROUPS:
        need(old[s]==1 and old[e]==term,'Original control mismatch')
        pages=paginate(text,width,row_bytes,advance,encode)
        need(term in (2,3) or len(pages)==1,'Unsupported page continuation')
        payload=b'\x02'.join(b''.join(b'\x01'+encode(line)+b'\0' for line in page) for page in pages)
        changes.append((s,e,payload));report.append({'offset':s,'pages':pages,'widths':[[sum(map(advance,line)) for line in page] for page in pages],'row_payload_plus_nul':[[len(encode(line))+1 for line in page] for page in pages]})
    for s,e,payload in reversed(changes):new=new[:s]+payload+new[e:]
    restored=new;delta=0
    positions=[]
    for s,e,payload in changes:positions.append((s+delta,e-s,s,payload));delta+=len(payload)-(e-s)
    for p,l,s,payload in reversed(positions):
        need(restored[p:p+len(payload)]==payload,'Reverse mismatch');restored=restored[:p]+old[s:s+l]+restored[p+len(payload):]
    need(restored==old,'Nontext changed');records[920]=new
    head=bytearray(talk[:base]);body=bytearray(talk[base:offsets[0]]);new_offsets=[]
    for i,r in enumerate(records):
        if i in {254,255,884,887}:
            need(records[i-1]==r,'Alias mismatch');off=new_offsets[-1]
        else:off=len(body);body.extend(r)
        new_offsets.append(off);struct.pack_into('<I',head,8+32*i,off)
    result=bytes(head+body);need(len(result)<=z,'Original slot overflow')
    for i,r in enumerate(records):need(result[base+new_offsets[i]:base+new_offsets[i]+len(r)]==r,'Record readback')
    out=bytearray(pack);struct.pack_into('<I',out,t+36,len(result));out[o:o+z]=result+bytes(z-len(result))
    need(len(out)==len(pack) and out[:t+36]==pack[:t+36] and out[t+40:o]==pack[t+40:o],'Physical pack changed')
    return bytes(out),{'width_px_candidate':width,'row_bytes_candidate':row_bytes,'groups':report,'pages':sum(len(g['pages']) for g in report),'pack_size':len(out),'talk_size':len(result),'record_size':len(new),'pack_sha256':sha(out),'untouched_records_verified':n-1,'runtime_certified':False,'persistent_renderer_certified':False,'release_allowed':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('pack','fnt','ftd','output'):p.add_argument(n,type=Path)
    p.add_argument('--width',type=int,required=True);p.add_argument('--row-bytes',type=int,required=True)
    p.add_argument('--diagnostic',action='store_true',required=True)
    a=p.parse_args();out,qa=build(a.pack.read_bytes(),a.fnt.read_bytes(),a.ftd.read_bytes(),a.width,a.row_bytes)
    with a.output.open('xb') as f:f.write(out)
    print(json.dumps(qa,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
