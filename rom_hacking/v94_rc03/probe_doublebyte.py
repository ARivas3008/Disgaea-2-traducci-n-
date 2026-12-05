#!/usr/bin/env python3
"""V94-RC03 probe: three groups of event 101, validated dynamically in PPSSPP.
Inputs are original SCRIPTPACK and decoded RC02 START. Outputs are internal
diagnostic resources only, NOT an accumulated release or distributable ROM.
"""
import argparse, hashlib, pathlib, struct, string
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def index(b):
    if len(b)==1:return b[0]-31
    return 96+((b[0]-0x81) if b[0]<0xe0 else (b[0]-0xe0+31))*192+b[1]-0x40
def member_ranges(b):
    n=struct.unpack_from("<I",b)[0];base=16+32*n;prev=0;out={}
    for i in range(n):
        e=struct.unpack_from("<I",b,16+32*i)[0]
        name=b[20+32*i:48+32*i].split(b"\0")[0].decode()
        need(prev<=e<=len(b)-base and name not in out,"member")
        out[name]=(base+prev,base+e);prev=e
    need(base+prev==len(b),"archive length")
    return out
def font_aliases(src):
    need(sha(src)=="dbb1b6429dd6c91b520a97a4e92b3555daf22d47d63004ebebc852b1f1604869","RC02 decoded START")
    a=bytearray(src);members=member_ranges(src)
    fnt=members["fontB.fnt"][0];ftd=members["fontB.ftd"][0]
    codes={}
    for i,c in enumerate(string.printable[:95]):
        if not 32<=ord(c)<=126:continue
        b=bytes((0xf0,0x5c+i+(0x5c+i>=0x7f)));k=index(b)
        need(struct.unpack_from("<H",src,fnt+2*k)[0]==0,"occupied alias")
        j=index(c.encode())
        glyph=struct.unpack_from("<H",src,fnt+2*j)[0]
        metric=struct.unpack_from("<H",src,ftd+2*j)[0]
        if c==" ":
            glyph=struct.unpack_from("<H",src,fnt+2*index(bytes.fromhex("8140")))[0];metric=0x0a00
        if glyph:
            struct.pack_into("<H",a,fnt+2*k,glyph)
            struct.pack_into("<H",a,ftd+2*k,metric)
            codes[c]=b
    need(len(codes)==90 and sha(a)=="d9a917a9d881c6ce8e3f6b28259178aeed59a0360f529f4b06bf2a722158ae1e","alias result")
    codes.update({c:bytes((0xf0,0x40+i)) for i,c in enumerate("áéíóúÁÉÍÓÚñÑüÜäàìùāō")})
    codes.update({c:bytes((0xf0,0x54+i)) for i,c in enumerate("¡¿«»º—·–")})
    return bytes(a),codes
def wrap(text,cap=27):
    lines=[];line=""
    for word in text.split(" "):
        need(0<len(word)<=cap,"word/control needs review")
        candidate=line+" "+word if line else word
        if line and len(candidate)>cap:lines.append(line);line=word
        else:line=candidate
    lines.append(line)
    need(" ".join(lines)==text,"lost text")
    return lines
def encode(text,codes):
    lines=wrap(text)
    def line(s):
        b=b"".join(codes[c] if c in codes else c.encode("cp932") for c in s)
        need(len(b)==2*len(s) and b"\0" not in b,"non-double-byte")
        return b"\x01"+b+b"\0"
    return b"\x02".join(b"".join(line(s) for s in lines[i:i+3]) for i in range(0,len(lines),3))
GROUPS=[
(85,117,2,"—Oye, ¿de verdad vas a hacerlo?"),
(140,212,3,"No hace falta todo esto. Con que yo encuentre al rey demonio Zenon, basta."),
(248,330,2,"¡De eso nada! Por más que lo hemos buscado, no hemos dado con él. Ya no nos queda otro remedio.")]
def rebuild(pack,codes):
    need(sha(pack)=="9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812","original pack")
    n=struct.unpack_from("<I",pack,12)[0]
    t=next(16+44*i for i in range(n) if pack[16+44*i:48+44*i].split(b"\0")[0]==b"talk01_jp.dat")
    o,z=struct.unpack_from("<II",pack,t+32);talk=pack[o:o+z]
    count=struct.unpack_from("<I",talk)[0];base=8+32*count
    offsets=[base+struct.unpack_from("<I",talk,8+32*i)[0] for i in range(count)]+[len(talk)]
    recs=[talk[offsets[i]:offsets[i+1]] for i in range(count)]
    old=recs[920]
    need(sha(old)=="9e4557f3ce1a57b0d696047b7eaddf44b06c479016471430830fe2bc0e5653b7","event original")
    new=old
    for start,end,terminal,text in reversed(GROUPS):
        need(old[start]==1 and old[end]==terminal,"group boundary")
        new=new[:start]+encode(text,codes)+new[end:]
    need(sha(new)=="d3e286ad30ea01e051f030f944dfe370c27bbf3b0ad5b410e480df312a5b9a9d","event output")
    recs[920]=new;head=bytearray(talk[:base]);body=bytearray(talk[base:offsets[0]]);new_offsets=[]
    for i,r in enumerate(recs):
        if i in {254,255,884,887}:
            need(recs[i-1]==r,"alias requires identical body")
            off=new_offsets[-1]
        else:off=len(body);body.extend(r)
        new_offsets.append(off);struct.pack_into("<I",head,8+32*i,off)
    result=bytes(head+body)
    need(len(result)<=z,"original slot")
    for i,r in enumerate(recs):
        need(result[base+new_offsets[i]:base+new_offsets[i]+len(r)]==r,"record pointer")
    out=bytearray(pack);struct.pack_into("<I",out,t+36,len(result))
    out[o:o+z]=result+bytes(z-len(result))
    need(sha(out)=="f3a183919c9415798ce8807c1e8448481321f6dc5ddc34f437400c46a1d880c3","pack output")
    return bytes(out)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("scriptpack","rc02_start_decoded","output"):p.add_argument(name,type=pathlib.Path)
    a=p.parse_args();font,codes=font_aliases(a.rc02_start_decoded.read_bytes())
    pack=rebuild(a.scriptpack.read_bytes(),codes)
    a.output.mkdir()
    (a.output/"START.probe.dec").write_bytes(font)
    (a.output/"SCRIPTPACK.probe.DAT").write_bytes(pack)
if __name__=="__main__":main()
