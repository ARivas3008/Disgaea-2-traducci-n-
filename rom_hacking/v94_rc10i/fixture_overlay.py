#!/usr/bin/env python3
"""RC10I: single-span coexistence fixture; not the cumulative RC10F index."""
import struct
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'v94_rc08'))
from disk_bank import I,A,J
def overlay_fixture(oldelf,body,start,end,ov):
    base=0x08804000;site=0x08891574;cave=0x08d41000;bank=0x240000
    assert body[start]==1 and body[end]==3 and len(ov)<=2048
    def fnv(b):
        h=2166136261
        for x in b:h=((h^x)*16777619)&0xffffffff
        return h
    code=[];labels={};fix=[];rel=[]
    def emit(w):code.append(w)
    def label(s):labels[s]=cave+4*len(code)
    def li(r,v):
        if isinstance(v,str):rel.append((len(code),r,v));v=0
        emit(I(15,r,'zero',v>>16));emit(I(13,r,r,v))
    def br(op,rs,rt,s):fix.append((len(code),op,rs,rt,s));emit(0);emit(0)
    def go(s):br(4,'zero','zero',s)
    def mov(d,s):emit(A(33,d,s))
    def add(d,s,v):emit(I(9,d,s,v))
    def lw(d,s,o):emit(I(35,d,s,o))
    def sw(d,s,o):emit(I(43,d,s,o))
    def lbu(d,s,o=0):emit(I(36,d,s,o))
    def call(addr):emit(J(addr,3));emit(0)
    emit(0x8c65d2b0);add('sp','sp',-96)
    regs='t0 t1 t2 t3 t4 t5 t6 t7 at v0 v1 a0 a2 a3 t8 t9 ra'.split()
    for i,r in enumerate(regs):sw(r,'sp',4*i)
    sw('a1','sp',68);emit(A(16,'t1'));sw('t1','sp',72);emit(A(18,'t1'));sw('t1','sp',76)
    li('t0','state');lw('t1','t0',0);br(4,'t1','zero','lookup');br(5,'t1','s2','exit')
    li('t2','overlay_end');br(5,'a1','t2','active_other')
    lw('a1','t0',4);sw('zero','t0',0);sw('a1','t0',16)
    lw('t1','t0',12);add('t1','t1',1);sw('t1','t0',12);go('exit')
    label('active_other');li('t3','overlay');emit(A(43,'t4','a1','t3'));br(5,'t4','zero','cancel')
    emit(A(43,'t4','a1','t2'));br(5,'t4','zero','exit')
    label('cancel');sw('zero','t0',0);lw('t1','t0',20);add('t1','t1',1);sw('t1','t0',20);go('exit')
    label('lookup')
    li('t1',0x08800000+start);emit(A(43,'t2','a1','t1'));br(5,'t2','zero','exit')
    li('t1',0x0a000000-len(body)+start+1);emit(A(43,'t2','a1','t1'));br(4,'t2','zero','exit')
    lbu('t1','a1');add('t2','zero',1);br(5,'t1','t2','exit')
    lbu('t1','a1',1);lbu('t2','a1',2);emit(A(38,'t1','t1','t2'));add('t2','zero',body[start+1]^body[start+2]);br(5,'t1','t2','exit')
    add('t1','a1',-start);li('t2','record');add('t3','zero',len(body))
    label('compare');lbu('t4','t1');lbu('t5','t2');br(5,'t4','t5','exit')
    add('t1','t1',1);add('t2','t2',1);add('t3','t3',-1);br(5,'t3','zero','compare')
    li('a0','path');add('a1','zero',1);mov('a2','zero');call(0x08964af0);br(1,'v0','zero','io_fail')
    sw('v0','sp',80);mov('a0','v0');li('a2',bank);mov('a3','zero');mov('a1','zero');mov('t0','zero')
    call(0x08964af8);li('t1',bank);br(5,'v0','t1','close_fail');br(5,'v1','zero','close_fail')
    lw('a0','sp',80);li('a1','overlay');add('a2','zero',len(ov));call(0x08964aa8);sw('v0','sp',84)
    lw('a0','sp',80);call(0x08964ac0);br(5,'v0','zero','io_fail')
    lw('t1','sp',84);add('t2','zero',len(ov));br(5,'t1','t2','io_fail')
    li('t1','overlay');add('t2','zero',len(ov));li('t3',2166136261);li('t4',16777619)
    label('checksum');lbu('t5','t1');emit(A(38,'t3','t3','t5'));emit(A(25,'zero','t3','t4'));emit(A(18,'t3'))
    add('t1','t1',1);add('t2','t2',-1);br(5,'t2','zero','checksum');li('t4',fnv(ov));br(5,'t3','t4','io_fail')
    lw('a1','sp',68);li('t0','state');lw('t1','t0',36);add('t1','t1',1);sw('t1','t0',36)
    sw('s2','t0',0);add('t1','a1',end-start);sw('t1','t0',4)
    sw('a1','t0',24);lw('t1','t0',8);add('t1','t1',1);sw('t1','t0',8);li('a1','overlay');go('exit')
    label('close_fail');lw('a0','sp',80);call(0x08964ac0)
    label('io_fail');lw('a1','sp',68);li('t0','state');lw('t1','t0',32);add('t1','t1',1);sw('t1','t0',32)
    label('exit');lw('t1','sp',72);emit(A(17,'zero','t1'));lw('t1','sp',76);emit(A(19,'zero','t1'))
    for i,r in enumerate(regs):lw(r,'sp',4*i)
    add('sp','sp',96);emit(J(site+8));emit(0x3c030001)
    labels['state']=(cave+4*len(code)+15)&~15
    labels['overlay']=labels['state']+48;labels['overlay_end']=labels['overlay']+len(ov)
    labels['record']=(labels['overlay_end']+15)&~15;labels['path']=labels['record']+len(body)
    for i,op,rs,rt,s in fix:code[i]=I(op,rt,rs,(labels[s]-(cave+4*i+4))//4)
    for i,r,s in rel:
        v=labels[s];code[i]=I(15,r,'zero',v>>16);code[i+1]=I(13,r,r,v)
    payload=struct.pack('<%dI'%len(code),*code)
    payload+=bytes(labels['state']-cave-len(payload))+struct.pack('<12I',0,0,0,0,0,0,0,0x52433149,0,0,0,0)+bytes(len(ov))
    payload+=bytes(labels['record']-cave-len(payload))+body+b'disc0:/PSP_GAME/SYSDIR/EBOOT.BIN\0'
    ph=struct.unpack_from('<I',oldelf,28)[0];hs=[struct.unpack_from('<8I',oldelf,ph+32*i) for i in range(2)]
    assert all(h[2]+h[5]<=cave for h in hs)
    off=(max(ph+64,max(h[1]+h[4] for h in hs))+15)&~15;newph=(off+len(payload)+15)&~15
    assert newph+96<=0x1c0000 and not any(oldelf[off:newph+96])
    a=bytearray(oldelf);a[off:off+len(payload)]=payload
    a[newph:newph+64]=oldelf[ph:ph+64];a[newph+64:newph+96]=struct.pack('<8I',1,off,cave,0,len(payload),len(payload),7,16)
    struct.pack_into('<I',a,28,newph);struct.pack_into('<H',a,44,3)
    so=site-base+0x54;assert a[so:so+8]==bytes.fromhex('b0d2658c0100033c');a[so:so+8]=struct.pack('<II',J(cave),0)
    assert a[0x1c0000:]==oldelf[0x1c0000:]
    a.extend(bytes(bank-len(a)));a.extend(ov)
    return bytes(a),{k:hex(v) for k,v in labels.items() if k in ('state','overlay','overlay_end','record')},len(payload)
