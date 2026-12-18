#!/usr/bin/env python3
"""A09B correction: exact native draw rectangles, bounded menu strings, local palette-index edits."""
from pathlib import Path
import sys,struct,json,mmap,re,hashlib,subprocess
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent
from native_b import dec,start,decode,sw,unsw,lzs_replay,atlas,clear_tile,SERIF
SHA=lambda x:hashlib.sha256(x).hexdigest()
BIAS=0x8803fac;BANK=0x18f000;EB=859052032;EL=3745216
M1={
1086:'Reencarnar y expiar delitos',1087:'Expiar delitos como Prinny',1088:'Dejar de ser Prinny',1089:'Subir precios en tiendas',1091:'Bajar precios en tiendas',1093:'Enemigos mucho más fuertes',1095:'Enemigos al máximo poder',1098:'Enemigos mucho más débiles',1100:'Enemigos al mínimo poder',1102:'Comprar cinturones',1104:'Comprar yesos ortopédicos',1106:'Aumentar contraataques',1107:'Más turnos de Magichange',1110:'Crear un viejo sospechoso',1111:'Crear una belleza voluptuosa',1112:'Crear una kunoichi, gozaru',1113:'Crear un hombre del ocaso',1114:'Crear un espadachín oriental',1115:'Crear un cazador del amor',1116:'Crear al guerrero definitivo',1119:'Aumentar medidor de bonif.',1123:'Abrir Cueva de entrenamiento',1124:'Romper sello de los Shura',1126:'Luchar con otro protagonista',1128:'Romper sello de santa caída',1129:'Luchar con otro rey demonio',1131:'Provocar a otro rey demonio',1132:'Romper el sello misterioso',1133:'Conocer al rey demonio supremo',1135:'Conocer al Superrey Baal',1136:'Maestro: Champloo',1137:'Maestra: Raspberyl',1138:'Maestro: Mao',1141:'Más influencia como senador',1143:'Cambiar nombre de objeto',1176:'Aumentar bonif. de salto',1177:'Aumentar bonif. de movimiento',1178:'Aumentar alcance de ataque',1179:'Aumentar contraataques',1180:'Aumentar prob. de crítico'}
for i,stat in enumerate(['PV','PH','ATQ','DEF','INT','RES','PRE','VEL']):
 M1[1144+i*2]='Leve aumento de '+stat
 M1[1160+i*2]='Aumentar crecimiento de '+stat
M2={1580:'Ayuda al héroe terrestre',1582:'Más ayuda al héroe terrestre',1583:'Convocar a Laharl (Flonne)',1587:'Influencia (senador local)',1589:'Material de armas (Herrero)',1590:'Más material de armas',1591:'Aún más material de armas',1602:'Experiencia de gran actriz',1609:'Pistola de Kuro (Kuro)',1612:'Bastón de Kuro (Kuro)',1614:'Juega en el castillo (Vine)',1617:'Mundo de los faroles (Kagami)',1619:'Apoyo a la policía (Kagome)',1621:'Más apoyo policial (Kagome)',1622:'Alumnos del Mal (Mao)'}
for i in range(10):M2[1592+i]=f'Fondos vs. Zenon {i+1} (Kotaro)'
D2={0:'Adell me mantiene (Rozalin)',2:'Amigo (Ranger rojo)',3:'Amigo (Ranger azul)',4:'Amigo (Ranger amarillo)',5:'Amigo (Ranger verde)',6:'Amigo (Ranger púrpura)',8:'Protagonista (Flonne)',9:'Protagonista (Laharl)',13:'Luchar con un fuerte (Priere)',14:'Unirme a ti (Jefe intermedio)',17:'Ser monstruo (Asagi)',22:'Influencia (sen. adormilado)',23:'Influencia (Orc Taro)',24:'Influencia (senador serio)',25:'Influencia (sen. volador)',27:'Influencia (sen. achispado)',42:'Protagonista (Raspberyl)',43:'Protagonista (Champloo)',46:'Más emociones (Protag. B)',49:'Puño de Toro (Toro)',50:'Espada de Kuro (Kuro)',51:'Lanza de Toro (Toro)',52:'Arco de Toro (Toro)',54:'Hacha de Toro (Toro)',57:'Algo interesante (Aramis)'}
def enc(s):
 return b''.join(bytes([240,64+'áéíóúüÁÉÍÓÚÜñÑ'.index(c)]) if c in 'áéíóú' else (b'\xf0J' if c=='ñ' else c.encode('ascii')) for c in s)
# Only five accented vowels and ñ used; core game's encoding verified in prior bank.
def main():
 base=Path(sys.argv[1]);jp=Path(sys.argv[2])
 with base.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m,jp.open('rb') as j,mmap.mmap(j.fileno(),0,access=mmap.ACCESS_READ) as orig:
  exe=bytearray(m[EB:EB+EL]);table=exe[0x8912350-BIAS:0x8912350-BIAS+160]
  def width(x):
   i=s=0
   while i<len(x):
    c=x[i];i+=1
    if c==240:c=x[i]+64;i+=1
    elif c>=128:i+=1;s+=15;continue
    s+=(table[c//2]>>(4*(c%2)))&15
   return s
  patches=[];report=[];mw=[]
  def patch(o,data):
   file=f'patch_{o}.bin';(P/file).write_bytes(data);patches.append((o,file))
  def inst(va,old,new,reason):
   o=va-BIAS;assert struct.unpack_from('<I',exe,o)[0]==old,(hex(va),hex(struct.unpack_from('<I',exe,o)[0]),hex(old))
   struct.pack_into('<I',exe,o,new);mw.append(dict(va=hex(va),before=hex(old),after=hex(new),reason=reason))
  inst(0x88d613c,0x00c05021,0x240a0018,'TOTAL: altura independiente de X, 24 px')
  for va,n in [(0x88d60cc,235),(0x88d6230,234),(0x88d62f4,235)]:
   inst(va,0x24440000|n,0x244400b9,'Columna numérica común; primer dígito X=205')
  # Item World: same menu in 2 and 4 row branches. Center 201 in PSP 480 px.
  for va in [0x8954644,0x89546fc]:inst(va,0x240400a4,0x2404008c,'Item World frame x=140')
  for va in [0x8954650,0x8954708]:inst(va,0x24070097,0x240700c9,'Item World frame width=201')
  for va in [0x895467c,0x89546b4,0x89546dc,0x8954734,0x895476c,0x89547a4,0x89547dc,0x8954804]:
   inst(va,0x240400ac,0x24040094,'Item World label/cursor x=148')
  # Set right column 128 width as before; label shortened via DB directly if exact START output succeeds.
  # Rewrite bank titles only where required, with a conservative upper bound ignoring kerning.
  for k,v in {**M1,**M2}.items():
   o=BANK+k*112;s=bytes(exe[o:o+112]).split(b'\0')[0];z=enc(v)
   if width(s)<=209:continue
   assert len(z)<112
   if width(z)>209: print('LONG',k,v,width(z),flush=True);raise ValueError(k)
   exe[o:o+112]=z.ljust(112,b'\0');report.append(dict(bank=k,old=s.hex(),new=v,old_width=width(s),new_width=width(z)))
  # Native indexed graphics in 30-member START_VM; only two bitplanes change.
  o=518193152;d=53108;l=struct.unpack_from('<I',m,d)[0];lp=struct.unpack_from('<I',orig,d)[0]
  packed=m[o:o+l];raw=dec(packed);members=list(start(raw));jm=dict(start(dec(orig[o:o+lp])));buf=bytearray(raw);pos=16+len(members)*32
  for name,b in members:
   z=bytearray(b)
   if name=='sys5.txp':
    _,q,p=decode(b);old=q.copy();tile=q[54:72,:104].copy()
    # Preserve approved pixels; compress the accent from 6 rows to 4 and extend capitals from 12 to 14.
    q[54:58,:104]=np.asarray(Image.fromarray(tile[:6]).resize((104,4),Image.Resampling.NEAREST))
    q[58:72,:104]=np.asarray(Image.fromarray(tile[6:]).resize((104,14),Image.Resampling.NEAREST))
    bb=(q[:,::2]|(q[:,1::2]<<4)).tobytes();z[-len(bb):]=bb
    assert np.array_equal(q[:54],old[:54]) and np.array_equal(q[72:],old[72:]) and np.array_equal(q[54:72,104:],old[54:72,104:])
    Image.fromarray(p[q]).save(P/'sys5_actual.png');report.append(dict(resource=name,changed_pixels=int((q!=old).sum()),damage_cap_height=14,damage_accent=4))
   if name=='state2.txp':
    _,q,p=decode(b,True,pal=6);_,jq,jp=decode(jm[name],True,pal=6);old=q.copy()
    assert np.array_equal(p,jp)
    # Native COLOR is the label of the upper-left count, CADENA is the lower-right count.
    src=q[223:250,262:372].copy()
    q[216:256,261:373]=jq[216:256,261:373]
    q[216:256,400:512]=0
    q[219:254,401:511]=np.asarray(Image.fromarray(src).resize((110,35),Image.Resampling.NEAREST))
    bb=sw(q,4);z[-len(bb):]=bb
    assert np.array_equal(q[:216],old[:216]) and np.array_equal(q[216:,:261],old[216:,:261]) and np.array_equal(q[216:,373:400],old[216:,373:400])
    Image.fromarray(p[q]).save(P/'state2_actual.png');report.append(dict(resource=name,changed_pixels=int((q!=old).sum()),top='COLOR',bottom='CADENA',uv=[[261,216,112,40],[400,216,112,40]]))
   buf[pos:pos+len(b)]=z;pos+=len(b)
  zz=lzs_replay(packed,bytes(buf));assert len(zz)<=1409024
  after=list(start(dec(zz)));assert [k for (k,a),(k2,b) in zip(members,after) if a!=b]==['state2.txp','sys5.txp']
  patch(o,zz);patch(d,struct.pack('<I',len(zz))+struct.pack('>I',len(zz)))
  report.append(dict(resource='START_VM',size_before=l,size_after=len(zz),unchanged_members=28))
  # Main START: preserve archive length and all unrelated members. Candidate generated separately.
  so=511639552;sd=52920;sl=struct.unpack_from('<I',m,sd)[0];sp=m[so:so+sl];sr=dec(sp);sm=list(start(sr));sb=bytearray(sr);pos=16+len(sm)*32
  for k,b in sm:
   z=bytearray(b)
   if k=='WISH2.dat':
    for i,v in D2.items():
     ix=8+i*140+40;old=b[ix:ix+46].split(b'\0')[0];nw=enc(v)
     assert len(nw)<46 and width(nw)<=209,(i,v,width(nw))
     if width(old)>209:
      # Write only through original terminator: preserves record alignment/remaining fields.
      assert len(nw)<=len(old),(i,v,len(nw),len(old))
      z[ix:ix+len(old)]=nw.ljust(len(old),b'\0')
      report.append(dict(resource=k,record=i,new=v,old_width=width(old),new_width=width(nw)))
   if k=='anm0000.dat':
    a=atlas(b,69,0);q=unsw(a['raw'],a['w'],a['h'],a['nb']);prior=q.copy();po=a['paloffs'][0];p=np.frombuffer(b[po:po+64],np.uint8).reshape(16,4)
    for i,ch in enumerate('NIVEL ↑'):
     q[:32,i*16:(i+1)*16]=0
     if ch!=' ':clear_tile(q,p,(i*16,0,16,32),ch,22,15,2,SERIF)
    clear_tile(q,p,(144,56,40,24),'¡MIRA!',16,15,2)
    clear_tile(q,p,(192,56,48,24),'¿AYUDA?',16,15,2)
    # 'NO DATA' in existing white square; maintain box and replace just the printed pixels.
    from PIL import ImageDraw,ImageFont
    fg=int(q[7,116]);region=q[2:29,113:142];cols,cnt=np.unique(region,return_counts=True);bg=int(cols[cnt.argmax()])
    # choose existing darker lavender ink (visible palette); unchanged white background.
    ink_candidates=[int(c) for c in cols if c!=bg and p[c,3]>0];fg=min(ink_candidates,key=lambda c:int(p[c,:3].sum()))
    q[3:28,114:141]=bg
    mask=Image.new('1',(27,25));dr=ImageDraw.Draw(mask);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',7)
    for tx,y in [('SIN',2),('DATOS',12)]:
     box=dr.textbbox((0,0),tx,font=font);dr.text(((27-(box[2]-box[0]))//2,y-box[1]),tx,font=font,fill=1)
    q[3:28,114:141][np.asarray(mask)]=fg
    tex=sw(q,a['nb']);z[a['o']:a['o']+len(tex)]=tex
    Image.fromarray(p[q]).save(P/'Atlas846_actual.png')
    report.append(dict(resource='Atlas846',native_uv=a['uv'],changed_pixels=int((prior!=q).sum())))
   sb[pos:pos+len(b)]=z;pos+=len(b)
  inst(0x8932cc8,0x00404821,0x24490010,'Use existing aprobación suffix; no change to indexed DB')
  # A capital A label will be supplied by native same-length pointer redirection later if needed.
  (P/'start_before.bin').write_bytes(sp);(P/'start_target.bin').write_bytes(sb)
  (P/'start_meta.json').write_text(json.dumps({'offset':so,'length':sl,'desired_members':['anm0000.dat','WISH2.dat']}))
  # Record all remaining width checks (bank/direct ordinary and bonus proposals).
  for fn,n,st,off in [('WISH.dat',81,92,10),('WISH2.dat',62,140,40)]:
   b=dict(members).get(fn) if fn=='WISH.dat' else dict(start(sb))[fn]
   for i in range(n):
    sx=b[8+i*st+off:8+(i+1)*st].split(b'\0')[0];match=re.fullmatch(rb'~@(\d+)@~',sx)
    if match:
     k=int(match[1]);sx=bytes(exe[BANK+k*112:BANK+(k+1)*112]).split(b'\0')[0]
    report.append(dict(wish=fn,index=i,max_advance=width(sx),fits_209=width(sx)<=209))
  patch(EB,exe);(P/'patches.json').write_text(json.dumps(patches,indent=2));(P/'edits.json').write_text(json.dumps({'mips':mw,'assets_and_titles':report},indent=2,ensure_ascii=False))
if __name__=='__main__':main()
