package menus
import (
 "bytes"
 "compress/gzip"
 _ "embed"
 "encoding/base64"
 "encoding/binary"
 "encoding/json"
 "fmt"
 "io"
 "os"
)
//go:embed system13_plan.json.gz
var system13Bundle []byte
type sysResource struct {
 Before string `json:"before"`
 After string `json:"after"`
 Ranges [][]json.RawMessage `json:"ranges"`
 Replacement string `json:"replacement"`
}
type sysArchive struct {
 Before string `json:"before"`
 After string `json:"after"`
 Size int `json:"size"`
 Members map[string]sysResource `json:"members"`
}
type sysDLC struct {
 First int `json:"first"`
 Last int `json:"last"`
 Input string `json:"input_edat"`
 Output string `json:"output_edat"`
 Start sysArchive `json:"start"`
}
type sysPlan struct {
 Source string `json:"source_iso"`
 Target string `json:"target_iso"`
 Base sysArchive `json:"base_start"`
 VM sysArchive `json:"vm_start"`
 External map[string]sysResource `json:"external"`
 DLC []sysDLC `json:"dlc"`
}
func readSystemPlan()sysPlan{
 g,e:=gzip.NewReader(bytes.NewReader(system13Bundle));must(e==nil,"Plan RC13A comprimido")
 b,e:=io.ReadAll(io.LimitReader(g,4<<20));ce:=g.Close()
 var p sysPlan;must(e==nil&&ce==nil&&json.Unmarshal(b,&p)==nil&&len(p.Base.Members)==8&&len(p.VM.Members)==9&&len(p.External)==2&&len(p.DLC)==5,"Plan RC13A inválido")
 return p
}
func systemResource(b []byte,p sysResource)[]byte{
 must(sum(b)==p.Before,"Recurso de entrada RC13A")
 var z []byte
 if p.Replacement!=""{
  must(len(p.Ranges)==0,"Reemplazo incompatible")
  enc,e:=base64.StdEncoding.DecodeString(p.Replacement);must(e==nil,"Base64 de sistema")
  g,e:=gzip.NewReader(bytes.NewReader(enc));must(e==nil,"Recurso comprimido")
  z,e=io.ReadAll(io.LimitReader(g,1<<20));ce:=g.Close();must(e==nil&&ce==nil,"Descompresión de sistema")
 }else{z=spacingEdits(b,p.Ranges)}
 must(sum(z)==p.After,"Recurso de salida RC13A")
 return z
}
func systemArchive(s []byte,p sysArchive)[]byte{
 must(sum(s)==p.Before,"START de entrada RC13A")
 raw:=decode(s);ch:=map[string][]byte{}
 for n,v:=range p.Members{ch[n]=systemResource(get(raw,n),v)}
 z:=compress(rebuild(raw,ch),s)
 must(len(z)==p.Size&&sum(z)==p.After,"START de salida RC13A")
 return z
}
func systemRead(f *os.File,off,szoff int64,cap int)[]byte{
 b:=readAt(f,szoff,8);n:=le(b);must(n>0&&n<=cap&&int(binary.BigEndian.Uint32(b[4:]))==n,"Tamaño de archivo ISO")
 return readAt(f,off,n)
}
func systemWrite(f *os.File,off,szoff int64,cap int,b []byte){
 must(len(b)<=cap,"Capacidad ISO de sistema")
 h:=make([]byte,8);put(h,len(b));binary.BigEndian.PutUint32(h[4:],uint32(len(b)))
 writeAt(f,off,b);writeAt(f,szoff,h)
}
func ApplySystem13(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13A: %v",v)}}()
 if update==nil{update=func(string,int){}}
 p:=readSystemPlan();f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.Source,"ISO RC12Y exacta")
 b:=systemArchive(startRead(f),p.Base)
 const vmoff int64=253024*2048
 const vmsize int64=53108
 const vmcap=688*2048
 v:=systemArchive(systemRead(f,vmoff,vmsize,vmcap),p.VM)
 c:=systemResource(readAt(f,charOff,102176),p.External["CHAR.DAT"])
 const dunoff int64=282880*2048
 d:=systemResource(readAt(f,dunoff,13208),p.External["DUNGEON.DAT"])
 update("Integrando tablas de sistema y menús secundarios...",90)
 startWrite(f,b);systemWrite(f,vmoff,vmsize,vmcap,v);writeAt(f,charOff,c);writeAt(f,dunoff,d)
 must(f.Sync()==nil,"Sincronización")
 h,e=hashFile(f);must(e==nil&&h==p.Target,"ISO RC13A final")
 q:=map[string]any{"version":"RC13A experimental","output_sha256":h,"base_start":p.Base.After,"vm_start":p.VM.After,"runtime_certified":false,"release_allowed":false}
 j,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e};return os.WriteFile(reportPath,j,0600)
}
func ApplySystemDLC13(path string,index int)(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13A DLC %d: %v",index,v)}}()
 p:=readSystemPlan();var v *sysDLC
 for i:=range p.DLC{if index>=p.DLC[i].First&&index<p.DLC[i].Last{must(v==nil,"DLC duplicado");v=&p.DLC[i]}}
 must(v!=nil,"Variante DLC ausente")
 b,e:=os.ReadFile(path);if e!=nil{return e}
 must(sum(b)==v.Input&&len(b)>=16&&string(b[:8])=="NISPACK\x00","DLC de entrada")
 cnt:=le(b[12:]);must(cnt>0&&cnt<1000&&16+44*cnt<=len(b),"Directorio DLC")
 o,n,at:=0,0,0
 for i:=0;i<cnt;i++{a:=16+i*44;nm:=string(bytes.SplitN(b[a:a+32],[]byte{0},2)[0]);if nm=="start_jp.lzs"{must(at==0,"START duplicado");o,n,at=le(b[a+32:]),le(b[a+36:]),a}}
 must(at>0&&o>=16+44*cnt&&o+n==len(b),"START DLC no terminal")
 z:=systemArchive(b[o:],v.Start)
 out:=append(append([]byte(nil),b[:o]...),z...);put(out[at+36:],len(z))
 must(sum(out)==v.Output,"DLC de salida")
 return os.WriteFile(path,out,0600)
}
