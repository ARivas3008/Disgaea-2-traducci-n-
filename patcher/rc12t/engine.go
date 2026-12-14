package main

import (
 "compress/gzip"
 "rc12t/menus"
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
 "strings"
)

//go:embed assets/*
var bundle embed.FS

type Patch struct {
 SourceSHA string `json:"source_sha256"`
 TargetSHA string `json:"target_sha256"`
 SourceSize int64 `json:"source_bytes"`
 TargetSize int64 `json:"target_bytes"`
 Delta string `json:"delta"`
 First int `json:"first,omitempty"`
 Last int `json:"last_exclusive,omitempty"`
}
type Manifest struct {
 Version string `json:"version"`
 Base *Patch `json:"base"`
 DLC []Patch `json:"dlc"`
 PBPHash string `json:"param_pbp_sha256"`
 DLCStatus string `json:"dlc_status"`
 FontBase *FontOverlay `json:"font_base"`
 FontDLC []Patch `json:"font_dlc"`
}
type Update func(string,int)
func readManifest() (Manifest,error) {
 var m Manifest
 b,e:=bundle.ReadFile("assets/manifest.json");if e!=nil{return m,e}
 e=json.Unmarshal(b,&m);return m,e
}
func checkFile(path, expected string, size int64) (*os.File,error) {
 f,e:=os.Open(path);if e!=nil{return nil,e}
 st,e:=f.Stat();if e!=nil||!st.Mode().IsRegular()||(size>=0&&st.Size()!=size){f.Close();return nil,fmt.Errorf("Tamaño o tipo de archivo incorrecto: %s",filepath.Base(path))}
 h:=sha256.New();if _,e=io.CopyBuffer(h,f,make([]byte,1<<20));e!=nil{f.Close();return nil,e}
 if !strings.EqualFold(hex.EncodeToString(h.Sum(nil)),expected){f.Close();return nil,fmt.Errorf("SHA-256 incorrecto: %s. Usa los archivos japoneses originales compatibles.",filepath.Base(path))}
 if _,e=f.Seek(0,io.SeekStart);e!=nil{f.Close();return nil,e}
 return f,nil
}
func applyDelta(src *os.File, dst string, p Patch, progress Update) (err error) {
 raw,e:=bundle.Open("assets/"+p.Delta);if e!=nil{return e};defer raw.Close()
 z,e:=gzip.NewReader(raw);if e!=nil{return e};defer z.Close()
 var magic [6]byte;if _,e=io.ReadFull(z,magic[:]);e!=nil||string(magic[:])!="D2DP1\x00"{return errors.New("Parche interno no válido")}
 f,e:=os.OpenFile(dst,os.O_CREATE|os.O_EXCL|os.O_WRONLY,0600);if e!=nil{return e}
 defer func(){f.Close();if err!=nil{os.Remove(dst)}}()
 h:=sha256.New();out:=io.MultiWriter(f,h);var written int64;var count int
 for {
  var op [1]byte;if _,e=io.ReadFull(z,op[:]);e!=nil{return e}
  if op[0]==0{break}
  var offset uint64;var n uint32
  switch op[0]{
  case 1:
   if e=binary.Read(z,binary.LittleEndian,&offset);e!=nil{return e}
   if e=binary.Read(z,binary.LittleEndian,&n);e!=nil{return e}
   if n==0||offset>uint64(p.SourceSize)||uint64(n)>uint64(p.SourceSize)-offset{return errors.New("Copia fuera del archivo original")}
  case 2:
   if e=binary.Read(z,binary.LittleEndian,&n);e!=nil{return e}
   if n==0{return errors.New("Bloque vacío en el parche")}
  default:return errors.New("Operación de parche desconocida")
  }
  if int64(n)>p.TargetSize-written{return errors.New("El parche excede el tamaño esperado")}
  if op[0]==1{_,e=io.CopyN(out,io.NewSectionReader(src,int64(offset),int64(n)),int64(n))}else{_,e=io.CopyN(out,z,int64(n))}
  if e!=nil{return e};written+=int64(n);count++
  if progress!=nil&&count%64==0{progress("Aplicando cambios...",int(written*100/p.TargetSize))}
 }
 var tail [1]byte;if n,e:=z.Read(tail[:]);n!=0||e!=io.EOF{return errors.New("Datos adicionales o CRC interno incorrecto")}
 if written!=p.TargetSize||!strings.EqualFold(hex.EncodeToString(h.Sum(nil)),p.TargetSHA){return errors.New("El SHA-256 de salida no coincide. No se ha conservado ningún archivo defectuoso.")}
 if e=f.Sync();e!=nil{return e};return f.Close()
}
func copyVerified(src *os.File,dst string) error{
 f,e:=os.OpenFile(dst,os.O_CREATE|os.O_EXCL|os.O_WRONLY,0600);if e!=nil{return e}
 _,e=io.Copy(f,src);ce:=f.Close();if e!=nil{return e};return ce
}
func findDLC(path string) (string,error) {
 for _,d:=range []string{path,filepath.Join(path,"ULJS00183"),filepath.Join(path,"PSP","GAME","ULJS00183"),filepath.Join(path,"PSP","SAVEDATA","ULJS00183")}{
  if f,e:=os.Stat(filepath.Join(d,"DL_JP_00.EDAT"));e==nil&&f.Mode().IsRegular(){return d,nil}
 }
 return "",errors.New("Selecciona la carpeta japonesa ULJS00183 que contiene los 18 EDAT y PARAM.PBP.")
}
func runPatch(iso,dlc,out string,update Update)(result string,err error){
 m,e:=readManifest();if e!=nil{return "",e}
 if update==nil{update=func(string,int){}}
 if m.Base==nil{return "",errors.New("Esta compilación no incluye todavía el parche del juego base.")}
 if iso==""||out==""{return "",errors.New("Selecciona la ISO japonesa y la carpeta de salida.")}
 if st,e:=os.Stat(out);e!=nil||!st.IsDir(){return "",errors.New("La ruta de salida debe ser una carpeta existente.")}
 update("Verificando ISO japonesa...",3)
 base,e:=checkFile(iso,m.Base.SourceSHA,m.Base.SourceSize);if e!=nil{return "",e};defer base.Close()
 type item struct{ name string; file *os.File; patch Patch }
 var files []item;var pb *os.File
 defer func(){for _,i:=range files{i.file.Close()};if pb!=nil{pb.Close()}}()
 if dlc!=""{
  if len(m.DLC)==0{return "",errors.New("El parche de DLC no está incluido en esta compilación.")}
  d,e:=findDLC(dlc);if e!=nil{return "",e}
  update("Verificando DLC japoneses...",8)
  pb,e=checkFile(filepath.Join(d,"PARAM.PBP"),m.PBPHash,-1);if e!=nil{return "",e}
  seen:=[18]bool{}
  for _,v:=range m.DLC{
   if v.First<0||v.Last>18||v.Last<=v.First{return "",errors.New("Inventario DLC inválido")}
   for j:=v.First;j<v.Last;j++{if seen[j]{return "",errors.New("Inventario DLC duplicado")};seen[j]=true
    n:=fmt.Sprintf("DL_JP_%02d.EDAT",j);f,e:=checkFile(filepath.Join(d,n),v.SourceSHA,v.SourceSize);if e!=nil{return "",e};files=append(files,item{n,f,v})
   }
  }
  for _,ok:=range seen{if !ok{return "",errors.New("Inventario DLC incompleto")}}
 }
 stage,e:=os.MkdirTemp(out,".disgaea2-");if e!=nil{return "",e};defer func(){if err!=nil{os.RemoveAll(stage)}}()
 name:="Disgaea 2 - Espanol (RC13D-P14 Experimental)"
 if len(files)>0{name+=" + DLC"}
 dest:=filepath.Join(stage,"Disgaea 2 - Espanol.iso")
 update("Parcheando juego base...",12)
 if e=applyDelta(base,dest,*m.Base,func(_ string,p int){update("Parcheando juego base...",12+p*63/100)});e!=nil{return "",e}
 if m.FontBase==nil{return "",errors.New("Falta la corrección tipográfica.")}
 update("Corrigiendo fuente v/z y dos puntos...",76)
 if e=applyFontISO(dest,*m.FontBase);e!=nil{return "",e}
 update("Integrando capítulos y prólogo aprobados...",78)
 if e=applyChapterISOWithoutNames(dest);e!=nil{return "",e}
 update("Integrando los 22 rótulos completos RC12P...",80)
 if e=applyNamesISO(dest);e!=nil{return "",e}
 if e=menus.Apply(dest,filepath.Join(stage,"QA_RC12T.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplySpacing(dest,filepath.Join(stage,"QA_RC12U.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyKerning(dest,filepath.Join(stage,"QA_RC12V.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyOpticalY(dest,filepath.Join(stage,"QA_RC12Y.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplySystem13(dest,filepath.Join(stage,"QA_RC13A.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyBank14(dest,filepath.Join(stage,"QA_RC13B.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyNames15(dest,filepath.Join(stage,"QA_RC13C.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyPunctuation16(dest,filepath.Join(stage,"QA_RC13D_P01.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyLayout16(dest,filepath.Join(stage,"QA_RC13D_P02.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyDialogueReset18(dest,filepath.Join(stage,"QA_RC13D_P04.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyDescriptionPages19(dest,filepath.Join(stage,"QA_RC13D_P05.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyNPCRoles20(dest,filepath.Join(stage,"QA_RC13D_P06.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyCompactISO21(dest,filepath.Join(stage,"QA_RC13D_P07.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyHot22(dest,filepath.Join(stage,"QA_RC13D_P10.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyLifetime23(dest,filepath.Join(stage,"QA_RC13D_P11.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyGeometry24(dest,filepath.Join(stage,"QA_RC13D_P13.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if e=menus.ApplyPageToggle25(dest,filepath.Join(stage,"QA_RC13D_P14.json"),func(s string,p int){update(s,p)});e!=nil{return "",e}
 if len(files)>0{
  d:=filepath.Join(stage,"ULJS00183");if e=os.Mkdir(d,0700);e!=nil{return "",e}
  if e=copyVerified(pb,filepath.Join(d,"PARAM.PBP"));e!=nil{return "",e}
  for i,v:=range files{update(fmt.Sprintf("Parcheando DLC %d/18...",i+1),97+i*2/18);if e=applyDelta(v.file,filepath.Join(d,v.name),v.patch,nil);e!=nil{return "",e};if e=applyFontDLC(filepath.Join(d,v.name),v.patch,m.FontDLC);e!=nil{return "",e};var idx int;if _,e=fmt.Sscanf(v.name,"DL_JP_%02d.EDAT",&idx);e!=nil{return "",e};if e=menus.ApplySystemDLC13(filepath.Join(d,v.name),idx);e!=nil{return "",e};if e=menus.ApplyBankDLC14(filepath.Join(d,v.name),idx);e!=nil{return "",e};if e=menus.ApplyLayoutDLC16(filepath.Join(d,v.name),idx);e!=nil{return "",e};if e=menus.ApplyCompactDLC21(filepath.Join(d,v.name),idx);e!=nil{return "",e}}
 }
 // Never replace an existing output folder.
 for n:=0;n<10000;n++{
  x:=name;if n>0{x=fmt.Sprintf("%s (%d)",name,n)}
  target:=filepath.Join(out,x)
  if _,e=os.Lstat(target);!os.IsNotExist(e){continue}
  if e=os.Rename(stage,target);e==nil{update("Parche completado. RC13D-P14 experimental.",100);return target,nil}
  return "",e
 }
 return "",errors.New("No hay un nombre de salida libre")
}
