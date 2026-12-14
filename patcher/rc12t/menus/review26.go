// RC13D-P15: correcciones parciales de textos, NO fase de distribución.
package menus

import (
 "bytes"
 "encoding/binary"
 "fmt"
 "hash/fnv"
 "os"
 "strconv"
)

const review26ISO = "ab782b4acfaf7070f088848fe0f379c0238de2b7741cb2eaa22a0b1989904813"
const review26ELF = "766760f8b445656f5e7f5e25f28b49717f43bbdba44175072d748b4a13a2158f"

type review26Edit struct { ID int; Before, After string }

// Solo etiquetas identificadas en el catálogo japonés; no tocar cadenas por coincidencia global.
var review26Labels = []review26Edit{
 {40, " conseguido!!", "¡Ya lo tienes!"},
 {175, "□Mostrar alcance de movimiento", "□Ver alcance"},
 {226, " conseguido!!", "¡Ya lo tienes!"},
 {788, "Precisión", "Acierto"},
 {814, "Se reiniciará el software", "Se reiniciará el juego."},
 {815, "y volverás a la pantalla de título", "Volverás a la pantalla de título."},
 {816, "Se perderán los datos de la partida actual", "Perderás el progreso actual."},
 {817, "¿Estás completamente seguro?", "¿Estás seguro?"},
 {871, "Compañía Rosen Queen, sucursal de la aldea de Holt", "Rosen Queen - Sucursal de Holt"},
 {933, "Escucha las canciones compradas o configura la música del Mundo de los Objetos", "Escucha tus temas o elige música del Mundo de los Objetos."},
 {941, "BGM del Mundo de los Objetos", "Música del M. Obj."},
 {1010, "Máximo de pisos recorridos en el Mundo de los Objetos", "Máx. de pisos recorridos"},
 {1011, "Total de pisos recorridos en el Mundo de los Objetos", "Total de pisos recorridos"},
 {1015, "Enemigos derrotados", "Derrotados"},
}
func review26Encode(s string) []byte {
 var out []byte
 for _,r:=range s {
  if r>=32 && r<=126 {out=append(out,byte(r));continue}
  if r=='□' {out=append(out,0x81,0xa0);continue}
  found:=false
  for i,c:=range []rune("áéíóúÁÉÍÓÚñÑüÜäàìùāō¡¿«»º—·") {
   if r==c {out=append(out,0xf0,byte(0x40+i));found=true;break}
  }
  must(found,"Carácter no soportado P15")
 }
 return out
}
func review26Resolve(b,elf []byte) []byte {
 if len(b)!=8 || !bytes.HasPrefix(b,[]byte("~@")) || !bytes.HasSuffix(b,[]byte("@~")) {return b}
 i,e:=strconv.Atoi(string(b[2:6]))
 must(e==nil&&i>=0&&i<1630,"Referencia P15")
 p:=0x18f000+i*112
 must(p+112<=len(elf),"Banco P15")
 row:=elf[p:p+108]
 h:=fnv.New32a();h.Write(row)
 must(h.Sum32()==binary.LittleEndian.Uint32(elf[p+108:p+112]),"Checksum fila P15")
 n:=bytes.IndexByte(row,0);must(n>0,"Fila P15 sin NUL")
 return row[:n]
}
func review26Match(b,elf []byte,s string) bool {
 return bytes.Equal(review26Resolve(b,elf),review26Encode(s))
}
func review26DB(b,elf []byte) []byte {
 must(len(b)>=8,"DB P15")
 var vals [][]byte
 for _,v:=range bytes.Split(b[8:],[]byte{0}) {if len(v)>0{vals=append(vals,v)}}
 must(len(vals)==1105,"Inventario DB P15")
 pack:=func()[]byte{
  o:=append([]byte(nil),b[:8]...)
  for _,v:=range vals{o=append(o,v...);o=append(o,0,0)}
  return append(o,make([]byte,(-len(o))&15)...)
 }
 must(bytes.Equal(pack(),b),"DB P15 no reversible")
 for _,x:=range review26Labels {
  must(review26Match(vals[x.ID],elf,x.Before),fmt.Sprintf("Preimagen DB P15 ID %d",x.ID))
  vals[x.ID]=review26Encode(x.After)
 }
 return pack()
}
func review26Field(b,elf []byte,off,cap int,before,after string) {
 must(off>=0&&off+cap<=len(b),"Campo fuera de tabla P15")
 f:=b[off:off+cap];n:=bytes.IndexByte(f,0)
 must(n>0&&review26Match(f[:n],elf,before),"Preimagen campo P15")
 for _,v:=range f[n:] {must(v==0,"Padding no nulo P15")}
 z:=review26Encode(after);must(len(z)<cap,"Campo largo P15")
 clear(f);copy(f,z)
}
func review26Char(b,elf []byte,outer bool) []byte {
 stride,count:=246,500
 if outer {stride,count=258,396}
 must(len(b)==8+stride*count,"Tabla CHAR P15")
 out:=append([]byte(nil),b...)
 // Sean: registro 286 compartido entre tabla interna y externa.
 must(review26Match(bytes.SplitN(b[8+286*stride:8+286*stride+23],[]byte{0},2)[0],elf,"Sean"),"Identidad Sean")
 review26Field(out,elf,8+286*stride+23,23,"Cartero","Cartera")
 // Tempei de la aldea: 303 existe solo en tabla interna. No generalizar a otras identidades.
 if !outer {
  must(review26Match(bytes.SplitN(b[8+303*stride:8+303*stride+23],[]byte{0},2)[0],elf,"Tempei"),"Identidad Tempei")
  review26Field(out,elf,8+303*stride+23,23,"Vendedor de música","Vendedora musical")
 }
 return out
}
func review26Music(b,elf []byte) []byte {
 out:=append([]byte(nil),b...)
 // Registro 0, campo 0; la descripción empieza en 0x30 y se conserva.
 review26Field(out,elf,0x18,24,"Reproducción aleatoria","Al azar")
 return out
}
// BuildReview26 genera solamente los recursos de una prueba interna.
// No escribe ISO, no modifica EBOOT, no activa esta fase en el instalador.
// Si una preimagen difiere, aborta sin devolver recursos.
func BuildReview26(iso string)(start,outer []byte,err error){
 defer func(){if v:=recover();v!=nil{start=nil;outer=nil;err=fmt.Errorf("P15: %v",v)}}()
 f,e:=os.Open(iso);if e!=nil{return nil,nil,e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==review26ISO,"ISO P14 exacta requerida")
 elf:=readAt(f,859052032,3713152);must(sum(elf)==review26ELF,"EBOOT P14 exacto")
 s:=startRead(f);raw:=decode(s)
 ch:=map[string][]byte{
  "InProgramTxtDB.dat":review26DB(get(raw,"InProgramTxtDB.dat"),elf),
  "char.dat":review26Char(get(raw,"char.dat"),elf,false),
  "music.dat":review26Music(get(raw,"music.dat"),elf),
 }
 outer=review26Char(readAt(f,charOff,102176),elf,true)
 start=compress(rebuild(raw,ch),s)
 must(len(start)<=capStart,"Capacidad START P15")
 return start,outer,nil
}
