package main

import (
 "bytes"
 "compress/zlib"
 "crypto/sha256"
 "encoding/base64"
 "encoding/binary"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "io"
 "os"
 "strings"
)

const namesManifestSHA = "0e34246f2f13a906eb5eea31f97e444963d6b710128084ca93f4dd16fd28c896"
const namesTextureSHA = "e6d75cafd2c788c439b30fe1c0b930d7760adc820720eac6336f885053f50026"

type namesRect struct {
 ID int `json:"id"`
 Label string `json:"label"`
 UV [4]int `json:"uv"`
}
type namesContext struct {
 VA uint32 `json:"va"`
 Size int `json:"size"`
 SHA string `json:"sha256"`
}
type namesManifest struct {
 Format string `json:"format"`
 Version string `json:"version"`
 Release bool `json:"release_allowed"`
 SourceSHA string `json:"source_sha256"`
 TargetSHA string `json:"target_sha256"`
 Size int `json:"size"`
 XOR string `json:"xor_zlib_base64"`
 Start uint32 `json:"renderer_start"`
 End uint32 `json:"renderer_end"`
 PreSHA string `json:"renderer_preimage_sha256"`
 RenderSHA string `json:"renderer_target_sha256"`
 RenderHex string `json:"renderer_target_hex"`
 Contexts []namesContext `json:"renderer_contexts"`
 Rects []namesRect `json:"rectangles"`
}
func namesHash(b []byte) string { h:=sha256.Sum256(b); return hex.EncodeToString(h[:]) }
func namesErr(s string) error { return fmt.Errorf("RC12P: %s",s) }

func parseNames(data []byte) (namesManifest,error) {
 var m namesManifest
 if namesHash(data)!=namesManifestSHA { return m,namesErr("manifiesto incorrecto") }
 if e:=json.Unmarshal(data,&m);e!=nil{return m,e}
 if m.Format!="D2-NAMES-1"||m.Version!="RC12P"||m.Release||m.Size!=32848||m.TargetSHA!=namesTextureSHA||m.Start!=0x0888fe9c||m.End!=0x0888ff88||len(m.Contexts)!=4||len(m.Rects)!=22{return m,namesErr("inventario inválido")}
 return m,nil
}

func namesRead(f io.ReaderAt,total,off int64,n int) ([]byte,error) {
 if n<0||off<0||off>total||int64(n)>total-off{return nil,namesErr("lectura fuera de extensión")}
 b:=make([]byte,n);_,e:=f.ReadAt(b,off);return b,e
}
type namesSpan struct { Off int64; Size int64 }
func namesOverlap(a,b namesSpan)bool{return a.Off<b.Off+b.Size&&b.Off<a.Off+a.Size}
func namesExtent(f io.ReaderAt,total int64,path string)(namesSpan,error){
 p,e:=namesRead(f,total,32768,2048);if e!=nil{return namesSpan{},e}
 if string(p[:7])!="\x01CD001\x01"{return namesSpan{},namesErr("ISO9660 inválido")}
 record:=p[156:190]
 readRec:=func(r []byte)(namesSpan,error){
  if len(r)<34{return namesSpan{},namesErr("registro ISO corto")}
  l:=binary.LittleEndian.Uint32(r[2:6]);n:=binary.LittleEndian.Uint32(r[10:14])
  if l!=binary.BigEndian.Uint32(r[6:10])||n!=binary.BigEndian.Uint32(r[14:18]){return namesSpan{},namesErr("registro ISO incoherente")}
  s:=namesSpan{int64(l)*2048,int64(n)};if s.Off>total||s.Size>total-s.Off{return namesSpan{},namesErr("miembro ISO incompleto")}
  return s,nil
 }
 s,e:=readRec(record);if e!=nil{return s,e}
 for _,part:=range strings.Split(path,"/"){
  if s.Size<=0||s.Size>16<<20{return namesSpan{},namesErr("directorio inválido")}
  buf,e:=namesRead(f,total,s.Off,int(s.Size));if e!=nil{return namesSpan{},e}
  found:=false
  for i:=0;i<len(buf);{
   ln:=int(buf[i]);if ln==0{i=(i/2048+1)*2048;continue}
   if ln<34||i+ln>len(buf){return namesSpan{},namesErr("directorio truncado")}
   r:=buf[i:i+ln];i+=ln
   if int(r[32])+33>len(r){return namesSpan{},namesErr("nombre ISO truncado")}
   name:=strings.SplitN(string(r[33:33+int(r[32])]),";",2)[0]
   if !strings.EqualFold(name,part){continue}
   if found{return namesSpan{},namesErr("miembro duplicado")}
   found=true;s,e=readRec(r);if e!=nil{return s,e}
  }
  if !found{return namesSpan{},namesErr("miembro ausente: "+part)}
 }
 return s,nil
}
func namesTXP(f io.ReaderAt,total int64)(namesSpan,error){
 s,e:=namesExtent(f,total,"PSP_GAME/USRDIR/TXPPACK.DAT");if e!=nil{return s,e}
 h,e:=namesRead(f,total,s.Off,16);if e!=nil{return s,e}
 count:=int(binary.LittleEndian.Uint32(h[12:16]))
 if string(h[:8])!="NISPACK\x00"||count<1||count>4096||int64(16+44*count)>s.Size{return s,namesErr("NISPACK inválido")}
 entries,e:=namesRead(f,total,s.Off+16,count*44);if e!=nil{return s,e}
 var out namesSpan;found:=false
 for i:=0;i<count;i++{r:=entries[i*44:(i+1)*44];if string(bytes.SplitN(r[:32],[]byte{0},2)[0])!="name.txp"{continue}
  off:=int64(binary.LittleEndian.Uint32(r[32:36]));n:=int64(binary.LittleEndian.Uint32(r[36:40]))
  if found||n!=32848||off<int64(16+44*count)||off>s.Size||n>s.Size-off{return s,namesErr("name.txp inválido")}
  found=true;out=namesSpan{s.Off+off,n}
 }
 if !found{return s,namesErr("falta name.txp")};return out,nil
}
func namesTexture(m namesManifest,old []byte)([]byte,error){
 if len(old)!=m.Size{return nil,namesErr("tamaño TXP")}
 if namesHash(old)==m.TargetSHA{return append([]byte(nil),old...),nil}
 if namesHash(old)!=m.SourceSHA{return nil,namesErr("preimagen TXP incorrecta")}
 raw,e:=base64.StdEncoding.Strict().DecodeString(m.XOR);if e!=nil{return nil,e}
 z,e:=zlib.NewReader(bytes.NewReader(raw));if e!=nil{return nil,e}
 delta,e:=io.ReadAll(io.LimitReader(z,int64(m.Size)+1));ce:=z.Close();if e!=nil{return nil,e};if ce!=nil{return nil,ce}
 if len(delta)!=m.Size{return nil,namesErr("longitud XOR")}
 out:=append([]byte(nil),old...);for i:=range out{out[i]^=delta[i]}
 if namesHash(out)!=m.TargetSHA{return nil,namesErr("hash TXP final")}
 return out,nil
}
func namesELFOffset(b []byte,va uint32,n int)(int,error){
 if len(b)<52||string(b[:6])!="\x7fELF\x01\x01"||n<0{return 0,namesErr("ELF descifrado requerido")}
 ph:=int(binary.LittleEndian.Uint32(b[28:32]));sz:=int(binary.LittleEndian.Uint16(b[42:44]));cnt:=int(binary.LittleEndian.Uint16(b[44:46]))
 if sz!=32||ph<52||ph>len(b)||cnt>(len(b)-ph)/sz{return 0,namesErr("cabeceras ELF inválidas")}
 for i:=0;i<cnt;i++{r:=b[ph+i*sz:ph+(i+1)*sz];if binary.LittleEndian.Uint32(r[:4])!=1{continue}
  off:=uint64(binary.LittleEndian.Uint32(r[4:8]));v:=uint64(binary.LittleEndian.Uint32(r[8:12]));size:=uint64(binary.LittleEndian.Uint32(r[16:20]))
  if uint64(va)>=v&&uint64(va)-v+uint64(n)<=size&&off+uint64(va)-v+uint64(n)<=uint64(len(b)){return int(off+uint64(va)-v),nil}
 }
 return 0,namesErr("VA no mapeada")
}
func namesRenderer(m namesManifest,b []byte)(int,[]byte,error){
 for _,c:=range m.Contexts{p,e:=namesELFOffset(b,c.VA,c.Size);if e!=nil{return 0,nil,e};if namesHash(b[p:p+c.Size])!=c.SHA{return 0,nil,namesErr(fmt.Sprintf("conflicto ELF %08x",c.VA))}}
 r,e:=hex.DecodeString(m.RenderHex);if e!=nil{return 0,nil,e}
 if len(r)!=236||namesHash(r)!=m.RenderSHA{return 0,nil,namesErr("rutina inválida")}
 p,e:=namesELFOffset(b,m.Start,len(r));if e!=nil{return 0,nil,e}
 h:=namesHash(b[p:p+len(r)])
 if h!=m.PreSHA&&h!=m.RenderSHA&&h!="68a5879d4c73ab60c4868be83c02f853541fe48f72985a68742ed00a27367077"{return 0,nil,namesErr("preimagen MIPS incompatible")}
 return p,r,nil
}
func namesValidate(m namesManifest,tx,render []byte)error{
 if len(tx)!=32848||namesHash(tx)!=m.TargetSHA||len(render)!=236{return namesErr("datos finales inválidos")}
 if hex.EncodeToString(tx[:16])!="00010001100000001000010000000100"{return namesErr("cabecera TXP")}
 if tx[19]!=0{return namesErr("índice transparente incorrecto")}
 pixel:=func(x,y int)byte{v:=tx[80+y*128+x/2];if x%2==1{return v>>4};return v&15}
 owner:=make([]int,256*256)
 for k,r:=range m.Rects{
  x,y,w,h:=r.UV[0],r.UV[1],r.UV[2],r.UV[3]
  if r.ID!=k+1||x<0||y<0||w<3||h<3||x+w>256||y+h>256||178+h>272{return namesErr("UV inválida")}
  for j,v:=range r.UV{if v<0||v>255||int(render[24+4*k+j])!=v{return namesErr("tabla MIPS no coincide con UV")}}
  if k==20&&r.UV!=m.Rects[19].UV{return namesErr("variantes Zenon inconsistentes")}
  for _,c:=range []int{88,176,304,392}{px:=c-w/2;if px<0{px=0};if px+w>480{px=480-w};if px<0||px+w>480{return namesErr("posición fuera de pantalla")}}
  ink:=false
  for yy:=y;yy<y+h;yy++{for xx:=x;xx<x+w;xx++{
   i:=yy*256+xx;v:=pixel(xx,yy)
   if owner[i]!=0&&!(k==20&&owner[i]==20){return namesErr("UV solapadas")}
   owner[i]=r.ID
   if v!=0{ink=true;if xx==x||xx==x+w-1||yy==y||yy==y+h-1{return namesErr("margen recortado")}}
  }}
  if !ink{return namesErr("rótulo vacío")}
 }
 for y:=0;y<256;y++{for x:=0;x<256;x++{if pixel(x,y)!=0&&owner[y*256+x]==0{return namesErr("píxel fuera de UV")}}}
 return nil
}

// Only called in the private runPatch staging directory after the other 19
// graphical records. No final output is published on any error.
func applyNamesISO(path string)error{
 data,e:=bundle.ReadFile("assets/names_rc12p.json");if e!=nil{return e};m,e:=parseNames(data);if e!=nil{return e}
 records,e:=loadChapterRanges();if e!=nil{return e}
 f,e:=os.OpenFile(path,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 st,e:=f.Stat();if e!=nil{return e};total:=st.Size()
 if total<854360064||total%2048!=0{return namesErr("ISO incompleta")}
 p,e:=namesRead(f,total,32768,2048);if e!=nil{return e}
 if string(p[:7])!="\x01CD001\x01"||int64(binary.LittleEndian.Uint32(p[80:84]))*2048>total{return namesErr("volumen ISO incompleto")}
 for _,s:=range []string{"SOUND_01_JP.DAT","SOUND_02_JP.DAT"}{a,e:=namesExtent(f,total,"PSP_GAME/USRDIR/"+s);if e!=nil{return e};if a.Size<=0{return namesErr("audio incompleto")}}
 tx,e:=namesTXP(f,total);if e!=nil{return e};es,e:=namesExtent(f,total,"PSP_GAME/SYSDIR/EBOOT.BIN");if e!=nil{return e}
 if es.Size<=0||es.Size>16<<20||namesOverlap(tx,es){return namesErr("extensiones incompatibles")}
 old,e:=namesRead(f,total,tx.Off,int(tx.Size));if e!=nil{return e}
 // If an older staging image already contains provisional names, reverse the
 // pinned historical delta before applying the direct RC12P delta.
 for _,r:=range records{if r.Name=="name.txp"&&namesHash(old)==r.NewSHA{
  if r.Size!=len(old)||r.OldSHA!=m.SourceSHA{return namesErr("nombre provisional incompatible")}
  raw,e:=base64.StdEncoding.Strict().DecodeString(r.XOR);if e!=nil{return e};z,e:=zlib.NewReader(bytes.NewReader(raw));if e!=nil{return e}
  d,e:=io.ReadAll(io.LimitReader(z,int64(len(old))+1));ce:=z.Close();if e!=nil{return e};if ce!=nil{return ce};if len(d)!=len(old){return namesErr("delta provisional inválido")}
  for i:=range old{old[i]^=d[i]};if namesHash(old)!=m.SourceSHA{return namesErr("preimagen recuperada incorrecta")}
 }}
 newTX,e:=namesTexture(m,old);if e!=nil{return e}
 elf,e:=namesRead(f,total,es.Off,int(es.Size));if e!=nil{return e};pos,render,e:=namesRenderer(m,elf);if e!=nil{return e}
 if e=namesValidate(m,newTX,render);e!=nil{return e}
 rp:=namesSpan{es.Off+int64(pos),int64(len(render))}
 verify:=func()error{n:=0;for _,r:=range records{if r.Name=="name.txp"{continue};s:=namesSpan{r.Offset,int64(r.Size)}
  if namesOverlap(s,tx)||namesOverlap(s,rp){return namesErr("conflicto con gráfico "+r.Name)}
  b,e:=namesRead(f,total,r.Offset,r.Size);if e!=nil{return e};if namesHash(b)!=r.NewSHA{return namesErr("gráfico no conservado: "+r.Name)};n++
 };if n!=19{return namesErr("inventario de gráficos")};return nil}
 if e=verify();e!=nil{return e}
 if _,e=f.WriteAt(newTX,tx.Off);e!=nil{return e};if _,e=f.WriteAt(render,rp.Off);e!=nil{return e}
 if e=f.Sync();e!=nil{return e}
 b,e:=namesRead(f,total,tx.Off,len(newTX));if e!=nil{return e};if !bytes.Equal(b,newTX){return namesErr("lectura final TXP")}
 b,e=namesRead(f,total,es.Off,int(es.Size));if e!=nil{return e};expected:=append([]byte(nil),elf...);copy(expected[pos:],render)
 if !bytes.Equal(b,expected){return namesErr("lectura final ELF")}
 return verify()
}
