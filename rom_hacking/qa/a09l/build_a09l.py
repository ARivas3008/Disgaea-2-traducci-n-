#!/usr/bin/env python3
"""Local A09K->A09L fixed-extent text corrections and save metadata. No game files included."""
from audit_gender import *
import zipfile, shutil
PRIOR='a0e17dea2ae0847bd9390469b00b46e9668fa365425bd59cab9058b6e7edfcdd'
SOURCE='afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55'
# All references to the edited rows are verified against native Japanese text in audit_gender.py.
ROWS={
 2658:('a la directora','al director'),2680:('Esa directora','Ese director'),2774:('la directora','el director'),
 3606:('Tranquila, directora','Calma, director'),3611:('directora','director'),
 4555:('Pero, mujer','Pero, oye'),4583:('directora','director'),4731:('D-directora','D-director'),
 5673:('directora','director'),6140:('Directora','Director'),6315:('estoy dispuesta a todo','haré lo que sea'),
 6702:('directora','director'),7123:('Directora','Director'),7129:('directora','director'),
 7562:('directora','director'),8311:('Directora','Director'),9553:('directora','director'),
 9682:('la competente','el competente'),9683:('directora','director'),9722:('de la directora','del director'),
 10098:('directora','director'),10254:('directora','director'),10257:('directora','director'),10271:('directora','director'),
}
# Exact original C string extents, including native null/alignment space; no relocation.
META=[
 (0x17dad0,0x17dafc,'Disgaea 2: Días del héroe oscuro'),
 (0x17db00,0x17db10,'== Sin datos =='),
 (0x17db14,0x17db3c,'Ep. 1: La hija única del rey demonio'),
 (0x17db3c,0x17db6c,'Ep. 2: Rozalin la mentirosa'),
 (0x17db6c,0x17db8c,'3: Descenso del dios demonio'),
 (0x17db8c,0x17dbb8,'Ep. 4: El plan secreto de Axel'),
 (0x17dbb8,0x17dbe0,'Ep. 5: Una promesa torpe'),
 (0x17dbe0,0x17dc04,'Ep. 6: El Coliseo'),
 (0x17dc04,0x17dc30,'Ep. 7: El torneo de las dudas'),
 (0x17dc30,0x17dc5c,'Ep. 8: Aparece el rey demonio Zenon'),
 (0x17dc5c,0x17dc7c,'9: Invocación del rey demonio'),
 (0x17dc7c,0x17dca0,'Ep. 10: Dos ninjas'),
 (0x17dca0,0x17dcbc,'Ep. 11: Despertar'),
 (0x17dcbc,0x17dce4,'Ep. 12: Asalto al castillo de Zenon'),
 (0x17dce4,0x17dd00,'Ep. final: La verdad'),
 (0x17dd00,0x17dd3c,'Cap. 1: Escuadrón Maligno Akuranger'),
 (0x17dd3c,0x17dd68,'Cap. 2: Makai Wars'),
 (0x17dd68,0x17dd98,'Cap. 3: Espectáculo con cena'),
 (0x17dd98,0x17ddcc,'Cap. 4: ¡Héroe oscuro!'),
 (0x17de10,0x17de8c,'      Protagonista: %s\n      Nivel: %d    Veces completado: %d\n      Tiempo de juego: %02d:%02d:%02d\n'),
 (0x17de90,0x17de9c,'Adell'),
 (0x17de9c,0x17deac,'Axel'),
]
def encode_payload(s):
 return b''.join(bytes([ord(c)]) if 32<=ord(c)<=126 else bytes([0xf0,codes[c]]) for c in s)
def replace1(s,a,b):
 assert s.count(a)==1,(s,a)
 return s.replace(a,b)
def main():
 with open('A09K.iso','rb') as f,open('../JP.iso','rb') as jf,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m,mmap.mmap(jf.fileno(),0,access=mmap.ACCESS_READ) as j:
  assert sha(m)==PRIOR and sha(j)==SOURCE
  t,s,p,r,read=unpack_iso(m);_,_,_,jr,_=unpack_iso(j)
  e=read('/PSP_GAME/SYSDIR/EBOOT.BIN');ee=bytearray(e);fnt,ftd=s['fontB.fnt'],s['fontB.ftd']
  assert struct.unpack_from('<I',e,0x1897ec)[0]==0x2d090000|N
  assert struct.unpack_from('<II',e,0x189adc)==(0x3c080039,0x35082800)
  def width(v):
   w=0
   for c in v:
    q=0x2360+codes[c];g=struct.unpack_from('<H',fnt,q*2)[0];x=15-(struct.unpack_from('<H',ftd,q*2)[0]>>8);assert g and 0<x<=15,(c,g,x);w+=x
   return w
  edits=[];rowmap={}
  for i,(a,b) in ROWS.items():
   pos=BANK+i*128;before=e[pos:pos+128];assert before[:3]==b'\x01\x7f\x1d'
   v=decode_payload(before[3:].split(b'\0')[0]);new=replace1(v,a,b);data=b'\x01\x7f\x1d'+encode_payload(new)+b'\0'
   assert len(data)<=128 and width(new)<=340 and width(new)<=width(v),(i,new,width(new),width(v))
   ee[pos:pos+128]=data.ljust(128,b'\0');rowmap[i]=(v,new)
   edits.append(dict(row=i,before=v,after=new,width_before=width(v),width_after=width(new)))
  # One inline F0 dialogue row, preserve exact number of native glyph pairs and record extent.
  n='talk09_jp.dat';record=930;ev,off,body=r[n][record];assert ev==906
  matches=[x for x in ROW.finditer(body) if 'directora' in decode(x[0],e)[0]];assert len(matches)==1
  x=matches[0];inline_old=decode(x[0],e)[0];old=inline_old;new=replace1(old,'directora','director')+' ';inline_new=new.rstrip()
  assert width(new)<=width(old)+1 and width(new)<=340
  raw=b'\x01'+b''.join(bytes([0xf0,codes[c]]) for c in new)+b'\0'
  assert len(raw)==len(x[0])
  newbody=body[:x.start()]+raw+body[x.end():];assert len(newbody)==len(body) and parts(body)[::2]==parts(newbody)[::2]
  talk=bytearray(p[n]);talk[off:off+len(body)]=newbody
  pack=nis_replace(read('/PSP_GAME/USRDIR/SCRIPTPACK.DAT'),{n:bytes(talk)})
  assert len(pack)==len(read('/PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
  # Save metadata string table; preserve pointers and original printf signature.
  md=[]
  for a,b,k in META:
   v=e[a:b];old=v.split(b'\0')[0].decode('utf8');assert v[len(old.encode()):]==bytes(b-a-len(old.encode())),hex(a)
   data=k.encode('utf8')+b'\0';assert len(data)<=b-a,(hex(a),len(data),b-a,k)
   assert re.findall(r'%[0-9]*[ds]',old)==re.findall(r'%[0-9]*[ds]',k)
   ee[a:b]=data.ljust(b-a,b'\0');md.append(dict(offset=hex(a),after=k,bytes=len(data),capacity=b-a))
  # Every row and all pointer words unaffected outside the allowed spans.
  allowed=[(BANK+i*128,BANK+(i+1)*128) for i in ROWS]+[(a,b) for a,b,k in META]
  last=0
  for a,b in sorted(allowed):
   assert ee[last:a]==e[last:a];last=b
  assert ee[last:]==e[last:] and len(ee)==len(e)
  refs=C.defaultdict(list);seen=set();allrefs=0;residual=[]
  for n0,rs in r.items():
   for i,(ev0,_,body0) in enumerate(rs):
    body2=newbody if n0=='talk09_jp.dat' and i==930 else body0
    pp=parts(body0);pj=parts(jr[n0][i][2])
    for z,q in enumerate(pp[1::2]):
     ids=[decode(x[0],e)[1] for x in ROW.finditer(q)]
     changed=[ix for ix in ids if ix in ROWS];allrefs+=sum(ix is not None for ix in ids)
     if changed:
      assert len(pp)==len(pj);jtxt=jt(pj[2*z+1]);assert 'ディレクター' in jtxt or (ev0==803 and '何だってやるわ' in jtxt) or (ev0==109 and 'でもよぉ' in jtxt and changed==[4555]),(n0,i,ev0,jtxt)
      seen.update(changed);refs[(n0,i,ev0)].extend(changed)
    for x in ROW.finditer(body2):
     v,ix=decode(x[0],ee)
     if re.search(r'directora|pero, mujer|dispuesta a todo',v,re.I):residual.append((n0,i,ev0,v))
  assert seen==set(ROWS) and not residual,(seen^set(ROWS),residual)
  refs[('talk09_jp.dat',930,906)]=[]
  # The 18 A09K DLCs contain no corrected-bank reference or matching inline error.
  dlcs=[];dz=zipfile.ZipFile(next(P('inputs').glob('*.zip')))
  for name in dz.namelist():
   if not name.endswith('.EDAT'):continue
   b=dz.read(name);members=dict(start(dec(dict(nis(b))['start_jp.lzs'])))
   for ev0,off0,rb in recs(members['talk00.dat']):
    for x in ROW.finditer(rb):
     v,ix=decode(x[0],e);assert ix not in ROWS and not re.search(r'directora|pero, mujer|dispuesta a todo',v,re.I),(name,ev0,v)
   dlcs.append(dict(file=name,sha256=sha(b)))
  assert len(dlcs)==18
  out=P('A09L.iso');shutil.copyfile('A09K.iso',out)
  files={'/PSP_GAME/SYSDIR/EBOOT.BIN':bytes(ee),'/PSP_GAME/USRDIR/SCRIPTPACK.DAT':pack}
  with out.open('r+b') as o:
   for name,b in files.items():
    pos,size=t[name];assert size==len(b);o.seek(pos);o.write(b)
  with out.open('rb') as of,mmap.mmap(of.fileno(),0,access=mmap.ACCESS_READ) as om:
   tt,ss,pp,rr,rread=unpack_iso(om);assert tt==t and ss==s
   assert all(rread(name)==files.get(name,read(name)) for name in t)
   assert all(rr[name][i]==((ev0,off0,newbody) if name=='talk09_jp.dat' and i==930 else (ev0,off0,b)) for name,rs in r.items() for i,(ev0,off0,b) in enumerate(rs))
   result=dict(source_sha256=SOURCE,base_sha256=PRIOR,iso_sha256=sha(om),iso_bytes=len(om),bank_rows=edits,inline=dict(event=906,record=930,archive='talk09_jp.dat',before=inline_old,after=inline_new,extent_preserved=True),physical_records=len(refs),events=len({ev0 for _,_,ev0 in refs}),references=[dict(file=n,record=i,event=ev0,rows=ids) for (n,i,ev0),ids in sorted(refs.items())],bank_references_checked=allrefs,metadata=md,dlc=dlcs,other_iso_members_unchanged=True,start_unchanged=True,all_record_extents_unchanged=True,static_verification=True)
  P('QA_A09L.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
  print('PASS',result['iso_sha256'],len(refs),result['events'],len(edits),len(md),allrefs,flush=True)
if __name__=='__main__':main()
