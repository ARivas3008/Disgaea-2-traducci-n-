package main

import (
 "bytes"
 "compress/gzip"
 "crypto/sha256"
 "embed"
 "encoding/binary"
 "encoding/hex"
 "encoding/json"
 "errors"
 "fmt"
 "io"
 "os"
 "path/filepath"
)

//go:embed assets/*
var assets embed.FS

type Row struct {
 Name string `json:"name"`
 Offset int64 `json:"offset"`
 SourceBytes int64 `json:"source_bytes"`
 TargetBytes int64 `json:"target_bytes"`
 SourceSHA string `json:"source_sha256"`
 TargetSHA string `json:"target_sha256"`
 Delta string `json:"delta"`
 DeltaSHA string `json:"delta_sha256"`
 SizeOffset int64 `json:"size_offset"`
 SourceSize uint32 `json:"source_size_value"`
 SizeValue uint32 `json:"size_value"`
}
type Stage struct { Name string `json:"name"`; SHA string `json:"sha"`; Rows []Row `json:"rows"` }
type Manifest struct { Original Row `json:"original"`; BaseDeltaSHA string `json:"base_delta_sha"`; Stages []Stage `json:"stages"`; TargetSize int64 `json:"target_size"`; TargetSHA string `json:"target_sha"` }
func hash(b []byte) string { h:=sha256.Sum256(b);return hex.EncodeToString(h[:]) }
func hashFile(f *os.File)(string,error){ if _,e:=f.Seek(0,0);e!=nil{return "",e};h:=sha256.New();_,e:=io.Copy(h,f);return hex.EncodeToString(h.Sum(nil)),e }
func require(ok bool,msg string)error {if !ok{return errors.New(msg)};return nil}
func asset(name,sha string)([]byte,error){ b,e:=assets.ReadFile("assets/"+name);if e!=nil{return nil,e};if hash(b)!=sha{return nil,fmt.Errorf("Recurso corrupto: %s",name)};return b,nil }
func delta(input io.ReaderAt, inputSize int64, packed []byte, out io.Writer, expected int64)error {
 z,e:=gzip.NewReader(bytes.NewReader(packed));if e!=nil{return e};defer z.Close()
 hdr:=make([]byte,6);if _,e=io.ReadFull(z,hdr);e!=nil{return e};if string(hdr)!="D2DP1\x00"{return errors.New("Cabecera de delta invalida")}
 var written int64
 for {
  op:=make([]byte,1);if _,e=io.ReadFull(z,op);e!=nil{return e}
  if op[0]==0 {if written!=expected{return errors.New("Tamano del delta incorrecto")};if n,e:=z.Read(op);n!=0||e!=io.EOF{return errors.New("Fin de delta incorrecto")};return nil}
  var n uint32; var offset uint64
  if op[0]==1 {if e=binary.Read(z,binary.LittleEndian,&offset);e!=nil{return e}}
  if op[0]!=1&&op[0]!=2{return errors.New("Operacion de delta invalida")}
  if e=binary.Read(z,binary.LittleEndian,&n);e!=nil{return e}
  if int64(n)>expected-written{return errors.New("Desbordamiento de salida")}
  var reader io.Reader=z
  if op[0]==1 {if offset>uint64(inputSize)||uint64(n)>uint64(inputSize)-offset{return errors.New("Lectura fuera de origen")};reader=io.NewSectionReader(input,int64(offset),int64(n))}
  if _,e=io.CopyN(out,reader,int64(n));e!=nil{return e};written+=int64(n)
 }
}
func install(source,dest string, progress func(string)) (err error) {
 raw,e:=assets.ReadFile("assets/manifest.json");if e!=nil{return e};var m Manifest;if e=json.Unmarshal(raw,&m);e!=nil{return e}
 s,e:=os.Open(source);if e!=nil{return e};defer s.Close()
 st,e:=s.Stat();if e!=nil{return e}
 if !st.Mode().IsRegular()||st.Size()!=m.Original.SourceBytes{return errors.New("ISO incorrecta. Se requiere la ISO japonesa original sin parches.")}
 if _,e=os.Lstat(dest);!os.IsNotExist(e){return errors.New("El destino ya existe. Selecciona un nombre nuevo.")}
 progress("Verificando ISO original")
 h,e:=hashFile(s);if e!=nil{return e};if h!=m.Original.SourceSHA{return errors.New("SHA-256 de la ISO original incorrecto")}
 f,e:=os.CreateTemp(filepath.Dir(dest),".disgaea2-*.partial");if e!=nil{return e};tmp:=f.Name();defer func(){f.Close();os.Remove(tmp)}()
 packed,e:=asset(m.Original.Delta,m.BaseDeltaSHA);if e!=nil{return e}
 progress("Aplicando base acumulativa")
 if e=delta(s,st.Size(),packed,f,m.Original.TargetBytes);e!=nil{return e}
 h,e=hashFile(f);if e!=nil{return e};if h!=m.Original.TargetSHA{return errors.New("Hash de base incorrecto")}
 for _,stage:=range m.Stages {
  progress("Aplicando "+stage.Name)
  for _,r:=range stage.Rows{
   fs,e:=f.Stat();if e!=nil{return e}
   if r.Offset<0||r.SourceBytes<0||r.TargetBytes<0||r.Offset>fs.Size()||r.SourceBytes>fs.Size()-r.Offset||r.Offset>m.TargetSize||r.TargetBytes>m.TargetSize-r.Offset{return errors.New("Rango de parche invalido")}
   old:=make([]byte,r.SourceBytes);if len(old)>0{if _,e=f.ReadAt(old,r.Offset);e!=nil{return e}}
   if hash(old)!=r.SourceSHA{return fmt.Errorf("Origen incorrecto: %s",r.Name)}
   d,e:=asset(r.Delta,r.DeltaSHA);if e!=nil{return e}
   var buf bytes.Buffer;if e=delta(bytes.NewReader(old),int64(len(old)),d,&buf,r.TargetBytes);e!=nil{return e}
   if hash(buf.Bytes())!=r.TargetSHA{return fmt.Errorf("Salida incorrecta: %s",r.Name)}
   if _,e=f.WriteAt(buf.Bytes(),r.Offset);e!=nil{return e}
   if r.SizeOffset!=0 {var b [8]byte;if _,e=f.ReadAt(b[:],r.SizeOffset);e!=nil{return e};if binary.LittleEndian.Uint32(b[:4])!=r.SourceSize||binary.BigEndian.Uint32(b[4:])!=r.SourceSize{return errors.New("Registro ISO9660 incorrecto")};binary.LittleEndian.PutUint32(b[:4],r.SizeValue);binary.BigEndian.PutUint32(b[4:],r.SizeValue);if _,e=f.WriteAt(b[:],r.SizeOffset);e!=nil{return e}}
  }
  h,e=hashFile(f);if e!=nil{return e};if h!=stage.SHA{return fmt.Errorf("SHA-256 incorrecto en %s",stage.Name)}
 }
 fs,e:=f.Stat();if e!=nil{return e};if fs.Size()!=m.TargetSize{return errors.New("Tamano final incorrecto")}
 h,e=hashFile(f);if e!=nil{return e};if h!=m.TargetSHA{return errors.New("SHA-256 final incorrecto")}
 if e=f.Sync();e!=nil{return e};if e=f.Close();e!=nil{return e}
 // Hard link publishes atomically without replacing an existing destination.
 // If filesystem does not support links, fail safely rather than overwrite.
 if e=publish(tmp,dest);e!=nil{return fmt.Errorf("No se pudo crear el destino sin sobrescribir: %w",e)}
 progress("SHA-256 final: "+h);return nil
}
