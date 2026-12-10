package main

import (
 "bytes"
 "crypto/sha256"
 "embed"
 "encoding/binary"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "io"
 "os"
 "path/filepath"
)

//go:embed labels.json
var bundle embed.FS
const pSHA="6b2d7f548e167065ec56587ed8beca5ecf3754f9396900008893a052e31d7160"
const qSHA="4f6693e6c90e1349ae7bd4dc7911829ea03d5bc4d71d31df404378313da5058b"
const pStart="2e180dce7f34f014692af5a2981f55ebddda74c9f2c1f249be3e8aef599b5135"
const qStart="bf45076f11f03ec995680e93ffd4271130883ee1ecee5392e81c3e99fc165f87"
const jpDB="e6789528c9ac5d54f36c5fb2dde44ef435771c58833fd8123bbcbc9e7d00a9fd"
const qDB="15e6b0185e873e0af524811f69c95b079be5681dd0baa9286890d50f8e604ae1"
const iJP="ddaac2d49c254c26d699ebcacdd7f2305884bb63a38de7b55918e125f5066bf9"
const oJP="6335e301d60e13ee56b1e45bdee065bd4358772d22926323e5319be0d04e0a9d"
const iES="13ac85023c62b011a712d0069e588596d001e7bfc5444fa2c632f9231d7886e5"
const oES="9f429b69dd31b65583a02dad6da5ab5ecc0ffa2e06ed149e588dcde8767ac428"
const startOff int64=511639552
const charOff int64=533397504
const sizeOff int64=52920
const capStart=5012594
const isoSize=862767104
type Update func(string,int)
type Menu struct { ID int `json:"id"`; Encoded string `json:"encoded"` }
type NPC struct { ID int `json:"id"`; Outer *int `json:"outer_id"`; Field int `json:"field"`; Hex string `json:"hex"` }
type Labels struct { Menus []Menu `json:"menus"`; NPC []NPC `json:"npc"` }
func sum(b []byte) string {return fmt.Sprintf("%x",sha256.Sum256(b))}
func hashFile(f *os.File)(string,error){if _,e:=f.Seek(0,0);e!=nil{return "",e};h:=sha256.New();_,e:=io.Copy(h,f);return fmt.Sprintf("%x",h.Sum(nil)),e}
func must(b bool,msg string){if !b{panic(msg)}}
func le(b []byte)int{return int(binary.LittleEndian.Uint32(b))}
func put(b []byte,n int){binary.LittleEndian.PutUint32(b,uint32(n))}
func payload(h string,cap int)[]byte{b,e:=hex.DecodeString(h);must(e==nil&&len(b)>0&&len(b)<cap&&!bytes.Contains(b,[]byte{0}),"Campo inválido");return b}
func labels()Labels{var x Labels;b,e:=bundle.ReadFile("labels.json");must(e==nil,"Faltan etiquetas");must(json.Unmarshal(b,&x)==nil&&len(x.Menus)==30&&len(x.NPC)==190,"Manifiesto inválido");return x}
func decode(b []byte)[]byte{
 must(len(b)>=16&&string(b[:4])=="dat\x00"&&le(b[8:])==len(b)-4&&le(b[4:])>0&&le(b[4:])<64<<20,"LZS inválido")
 n:=le(b[4:]);m:=b[12];o:=make([]byte,0,n)
 for i:=16;i<len(b);{
  c:=b[i];i++;if c!=m{o=append(o,c);continue}
  must(i<len(b),"LZS truncado");d:=int(b[i]);i++;if d==int(m){o=append(o,m);continue}
  must(i<len(b),"LZS truncado");l:=int(b[i]);i++;if d>int(m){d--}
  must(d>0&&d<=len(o)&&l>0&&len(o)+l<=n,"Referencia LZS inválida")
  for j:=0;j<l;j++{o=append(o,o[len(o)-d])}
 }
 must(len(o)==n,"Longitud LZS incorrecta");return o
}
func compress(raw,header []byte)[]byte{
 a:=raw;n:=len(a);m:=int(header[12]);head:=make([]int,65536);prev:=make([]int,256)
 for i:=range head{head[i]=-1};for i:=range prev{prev[i]=-1}
 hash:=func(p int)int{return ((int(a[p])*251+int(a[p+1]))*251+int(a[p+2]))&65535}
 insert:=func(p int){if p+2<n{h:=hash(p);prev[p&255]=head[h];head[h]=p}}
 o:=append([]byte(nil),header[:16]...)
 for p:=0;p<n;{
  best,dist:=0,0
  if p+2<n{maxlen:=min(254,n-p);for q:=head[hash(p)];q>=0&&p-q<=254;q=prev[q&255]{
   must(q<p,"Cadena LZS inválida");cap:=min(maxlen,p-q)
   if cap<4||a[q]!=a[p]||a[q+1]!=a[p+1]||a[q+2]!=a[p+2]{continue}
   k:=3;for k<cap&&a[q+k]==a[p+k]{k++}
   if k>best{best,dist=k,p-q;if k==maxlen{break}}
  }}
  step:=1
  if best>=4{d:=dist;if dist>=m{d++};o=append(o,byte(m),byte(d),byte(best));step=best}else{o=append(o,a[p]);if int(a[p])==m{o=append(o,a[p])}}
  for k:=0;k<step;k++{insert(p+k)};p+=step
 }
 put(o[4:],n);put(o[8:],len(o)-4);must(bytes.Equal(decode(o),raw),"Roundtrip LZS");return o
}
type Member struct{name string;data []byte}
func members(raw []byte)[]Member{
 must(len(raw)>=16,"START inválido");n:=le(raw);base:=16+32*n;must(n>0&&n<=256&&base<=len(raw),"Directorio START inválido")
 p:=base;out:=make([]Member,0,n);seen:=map[string]bool{}
 for i:=0;i<n;i++{at:=16+32*i;e:=base+le(raw[at:]);name:=string(bytes.SplitN(raw[at+4:at+32],[]byte{0},2)[0]);must(!seen[name]&&p<=e&&e<=len(raw),"Miembro START inválido");seen[name]=true;out=append(out,Member{name,raw[p:e]});p=e}
 must(p==len(raw),"Cola START");return out
}
func rebuild(raw []byte,changes map[string][]byte)[]byte{
 ms:=members(raw);o:=append([]byte(nil),raw[:16+32*len(ms)]...);base:=len(o);used:=0
 for i,x:=range ms{b:=x.data;if v,ok:=changes[x.name];ok{b=v;used++};o=append(o,b...);put(o[16+32*i:],len(o)-base)}
 must(used==len(changes),"Recurso no encontrado");after:=members(o)
 for i,x:=range ms{b:=x.data;if v,ok:=changes[x.name];ok{b=v};must(after[i].name==x.name&&bytes.Equal(after[i].data,b),"Recurso cambiado inesperadamente")}
 return o
}
func get(raw []byte,n string)[]byte{for _,x:=range members(raw){if x.name==n{return x.data}};panic("No existe "+n)}
func patchMenus(db []byte,x Labels)[]byte{
 must(sum(db)==jpDB,"Tabla japonesa de sistema no coincide")
 items:=[][]byte{};for _,v:=range bytes.Split(db[8:],[]byte{0}){if len(v)>0{items=append(items,v)}}
 must(len(items)==1105,"Cantidad de etiquetas incorrecta")
 pack:=func()[]byte{o:=append([]byte(nil),db[:8]...);for _,v:=range items{o=append(o,v...);o=append(o,0,0)};return append(o,make([]byte,(-len(o))&15)...)}
 must(bytes.Equal(pack(),db),"Tabla original no reversible")
 seen:=map[int]bool{};for _,v:=range x.Menus{must(v.ID>=0&&v.ID<len(items)&&!seen[v.ID],"ID de menú duplicado");seen[v.ID]=true;items[v.ID]=payload(v.Encoded,1024)}
 o:=pack();must(sum(o)==qDB,"Resultado de menú RC12Q-B no coincide");return o
}
func patchNPC(inner,outer []byte,x Labels)([]byte,[]byte){
 must(sum(inner)==iJP&&sum(outer)==oJP,"Tablas NPC originales no coinciden")
 ni,no:=append([]byte(nil),inner...),append([]byte(nil),outer...)
 must(len(ni)==8+500*246&&len(no)==8+396*258,"Tamaño de tabla NPC")
 for j,v:=range x.NPC{must(v.ID==271+j/2&&v.Field==j%2,"Orden de NPC");b:=payload(v.Hex,23);p:=8+v.ID*246+23*v.Field
  clear(ni[p:p+23]);copy(ni[p:p+23],b)
  oi:=v.ID;if oi>=305{oi-=2}
  if v.ID==303||v.ID==304{must(v.Outer==nil,"Mapeo externo");continue}
  must(v.Outer!=nil&&*v.Outer==oi,"Mapeo externo");p=8+oi*258+23*v.Field;clear(no[p:p+23]);copy(no[p:p+23],b)
 }
 must(sum(ni)==iES&&sum(no)==oES,"Hash de tablas NPC resultantes");return ni,no
}
func readAt(f *os.File,off int64,n int)[]byte{b:=make([]byte,n);_,e:=f.ReadAt(b,off);must(e==nil,"Lectura ISO incompleta");return b}
func writeAt(f *os.File,off int64,b []byte){n,e:=f.WriteAt(b,off);must(e==nil&&n==len(b),"Escritura ISO incompleta")}
func startRead(f *os.File)[]byte{b:=readAt(f,sizeOff,8);n:=le(b);must(n>0&&n<=capStart&&int(binary.BigEndian.Uint32(b[4:]))==n,"Tamaño START incorrecto");return readAt(f,startOff,n)}
func startWrite(f *os.File,b []byte){must(len(b)<=capStart,"START excede capacidad; no se publicó la ISO");d:=make([]byte,8);put(d,len(b));binary.BigEndian.PutUint32(d[4:],uint32(len(b)));writeAt(f,startOff,b);writeAt(f,sizeOff,d);must(bytes.Equal(startRead(f),b),"Lectura posterior START")}
func runPatch(iso,dlc,out string,update Update)(result string,err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("%v",v);result=""}}()
 if update==nil{update=func(string,int){}}
 must(dlc=="","Conserva tus DLC RC12P en su carpeta original; este actualizador no los modifica.")
 f,e:=os.Open(iso);if e!=nil{return "",e};defer f.Close()
 st,e:=f.Stat();must(e==nil&&st.Mode().IsRegular()&&st.Size()==isoSize,"Selecciona la ISO RC12P o RC12Q-B de tamaño completo.")
 update("Verificando ISO acumulativa...",5);h,e:=hashFile(f);must(e==nil&&(h==pSHA||h==qSHA),"SHA-256 no compatible. Requiere RC12P o RC12Q-B exacta.")
 stage,e:=os.MkdirTemp(out,".rc12s-");if e!=nil{return "",e};defer os.RemoveAll(stage)
 dest:=filepath.Join(stage,"Disgaea 2 - Espanol.iso")
 g,e:=os.OpenFile(dest,os.O_CREATE|os.O_EXCL|os.O_RDWR,0600);if e!=nil{return "",e};defer g.Close()
 update("Copiando base sin modificar el original...",15)
 _,e=f.Seek(0,0);must(e==nil,"Seek origen");copied,e:=io.Copy(g,f);must(e==nil&&copied==isoSize,"Copia incompleta")
 x:=labels();s:=startRead(g);raw:=decode(s)
 if h==pSHA{must(sum(s)==pStart,"START RC12P incorrecto");update("Integrando menús RC12Q-B...",40)
  s=compress(rebuild(raw,map[string][]byte{"InProgramTxtDB.dat":patchMenus(get(raw,"InProgramTxtDB.dat"),x)}),s)
  must(sum(s)==qStart,"START RC12Q-B no coincide");startWrite(g,s);hh,e:=hashFile(g);must(e==nil&&hh==qSHA,"ISO RC12Q-B no coincide");raw=decode(s)
 }else{must(sum(s)==qStart&&sum(get(raw,"InProgramTxtDB.dat"))==qDB,"START RC12Q-B incorrecto")}
 update("Integrando etiquetas de proximidad RC12R...",65)
 outer:=readAt(g,charOff,102176);ni,no:=patchNPC(get(raw,"char.dat"),outer,x)
 newStart:=compress(rebuild(raw,map[string][]byte{"char.dat":ni}),s)
 startWrite(g,newStart);writeAt(g,charOff,no);must(bytes.Equal(readAt(g,charOff,len(no)),no),"Lectura posterior CHAR")
 must(g.Sync()==nil,"No se pudo sincronizar la salida");update("Verificando resultado...",90);final,e:=hashFile(g);must(e==nil,"Hash final");must(g.Close()==nil,"Cierre de ISO")
 report:=map[string]any{"version":"RC12S experimental","source_sha256":h,"output_sha256":final,"start_sha256":sum(newStart),"start_size":len(newStart),"npc_inner_sha256":sum(ni),"npc_outer_sha256":sum(no),"menus":30,"npc_fields":376,"dlc_modified":false,"runtime_certified":false,"release_allowed":false}
 b,e:=json.MarshalIndent(report,"","  ");must(e==nil&&os.WriteFile(filepath.Join(stage,"QA_RC12S.json"),b,0600)==nil,"Informe")
 for i:=0;i<10000;i++{name:="Disgaea 2 - Espanol (RC12S experimental)";if i>0{name+=fmt.Sprintf(" (%d)",i)};target:=filepath.Join(out,name);if _,e=os.Lstat(target);!os.IsNotExist(e){continue};if e=os.Rename(stage,target);e!=nil{return "",e};update("Integración terminada (beta sin certificar).",100);return target,nil}
 return "",fmt.Errorf("No hay carpeta de salida disponible")
}
