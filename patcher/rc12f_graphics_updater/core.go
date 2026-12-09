package main

import (
 "bytes"
 "compress/zlib"
 "crypto/sha256"
 _ "embed"
 "encoding/base64"
 "encoding/hex"
 "encoding/json"
 "errors"
 "fmt"
 "io"
 "os"
 "path/filepath"
 "strings"
)

//go:embed graphics.json
var graphicManifest []byte

const manifestSHA = "7256afc6fdf06ecb0930e6a8329bde1074540af934be7f7ec84e2c8817a73308"
const expectedSize int64 = 862767104
type graphicRange struct {
 Name string `json:"name"`
 Offset int64 `json:"offset"`
 Size int `json:"size"`
 Old string `json:"sha256_original"`
 New string `json:"sha256_modified"`
 Delta string `json:"xor_zlib_base64"`
}
type plan struct {Format string `json:"format"`; Records []graphicRange `json:"records"`}
type change struct {r graphicRange; b []byte}
func digest(b []byte) string {h:=sha256.Sum256(b);return hex.EncodeToString(h[:])}
func inventory() (plan,error) {
 var m plan
 if digest(graphicManifest)!=manifestSHA{return m,errors.New("Manifiesto interno incorrecto")}
 if e:=json.Unmarshal(graphicManifest,&m);e!=nil{return m,e}
 if m.Format!="D2-CHAPTER-1"||len(m.Records)!=20{return m,errors.New("Inventario incorrecto")}
 return m,nil
}
func preflight(f *os.File,m plan)([]change,error){
 var pending []change;var end int64
 st,e:=f.Stat();if e!=nil{return nil,e}
 for _,r:=range m.Records {
  if r.Offset<end||r.Size<=0||r.Size>131072||r.Offset>st.Size()-int64(r.Size){return nil,fmt.Errorf("Rango incorrecto: %s",r.Name)}
  end=r.Offset+int64(r.Size)
  b:=make([]byte,r.Size);if _,e=f.ReadAt(b,r.Offset);e!=nil{return nil,e}
  h:=digest(b);if h==r.New{continue};if h!=r.Old{return nil,fmt.Errorf("Conflicto en %s. No se ha modificado la ISO.",r.Name)}
  d,e:=base64.StdEncoding.DecodeString(r.Delta);if e!=nil{return nil,e}
  z,e:=zlib.NewReader(bytes.NewReader(d));if e!=nil{return nil,e}
  v,e:=io.ReadAll(io.LimitReader(z,int64(r.Size)+1));ce:=z.Close()
  if e!=nil{return nil,e};if ce!=nil{return nil,ce};if len(v)!=len(b){return nil,errors.New("Delta inválido")}
  for i:=range b {b[i]^=v[i]}
  if digest(b)!=r.New{return nil,fmt.Errorf("Hash de salida incorrecto: %s",r.Name)}
  pending=append(pending,change{r,b})
 }
 return pending,nil
}
func apply(f *os.File,m plan) error {
 pending,e:=preflight(f,m);if e!=nil{return e}
 for _,c:=range pending{if _,e=f.WriteAt(c.b,c.r.Offset);e!=nil{return e}}
 if e=f.Sync();e!=nil{return e}
 for _,r:=range m.Records{b:=make([]byte,r.Size);if _,e=f.ReadAt(b,r.Offset);e!=nil{return e};if digest(b)!=r.New{return fmt.Errorf("Error al releer: %s",r.Name)}}
 return nil
}
func updateISO(src string)(result string,err error){
 m,e:=inventory();if e!=nil{return "",e}
 f,e:=os.Open(src);if e!=nil{return "",e};defer f.Close()
 st,e:=f.Stat();if e!=nil{return "",e}
 if !st.Mode().IsRegular()||st.Size()!=expectedSize{return "",errors.New("Selecciona la ISO de juego base ya parcheada con RC11T (862767104 bytes). No selecciones la ISO japonesa original.")}
 var pvd [7]byte;if _,e=f.ReadAt(pvd[:],16*2048);e!=nil||string(pvd[:])!="\x01CD001\x01"{return "",errors.New("ISO9660 incorrecta")}
 if _,e=preflight(f,m);e!=nil{return "",e}
 dir:=filepath.Dir(src)
 stem:=strings.TrimSuffix(filepath.Base(src),filepath.Ext(src))
 target:=filepath.Join(dir,stem+" - RC12F.iso")
 if _,e=os.Lstat(target);!os.IsNotExist(e){return "",errors.New("Ya existe la salida RC12F. Muévela o renómbrala antes de continuar.")}
 tmp,e:=os.CreateTemp(dir,".disgaea2-rc12f-*.iso");if e!=nil{return "",e}
 defer func(){tmp.Close();if err!=nil{os.Remove(tmp.Name())}}()
 if _,e=io.Copy(tmp,f);e!=nil{return "",e}
 if e=apply(tmp,m);e!=nil{return "",e}
 if e=tmp.Close();e!=nil{return "",e}
 // Publish without replacing an existing file.
 if _,e=os.Lstat(target);!os.IsNotExist(e){return "",errors.New("La salida ya existe")}
 if e=publishNoReplace(tmp.Name(),target);e!=nil{return "",e}
 return target,nil
}
