package menus

import (
 "bytes"
 "compress/gzip"
 _ "embed"
 "encoding/json"
 "fmt"
 "io"
 "os"
)

//go:embed bank14_plan.json.gz
var bank14Bundle []byte
type bank14Manifest struct {
 Source string `json:"source_iso"`
 Target string `json:"target_iso"`
 Base sysArchive `json:"base_start"`
 VM sysArchive `json:"vm_start"`
 External map[string]sysResource `json:"external"`
 ELF sysResource `json:"elf"`
 DLC []sysDLC `json:"dlc"`
}
func loadBank14()bank14Manifest{
 g,e:=gzip.NewReader(bytes.NewReader(bank14Bundle));must(e==nil,"Plan RC13B gzip")
 b,e:=io.ReadAll(io.LimitReader(g,4<<20));ce:=g.Close()
 var p bank14Manifest
 must(e==nil&&ce==nil&&sum(b)=="af4c27ba3fb4a879a266f067796d93f1c4820df4015f32649fbca3065b91541d"&&json.Unmarshal(b,&p)==nil&&len(p.Base.Members)==8&&len(p.VM.Members)==8&&len(p.External)==2&&len(p.DLC)==5,"Plan RC13B inválido")
 return p
}
func ApplyBank14(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13B: %v",v)}}()
 if update==nil{update=func(string,int){}}
 p:=loadBank14();f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.Source,"ISO RC13A exacta")
 b:=systemArchive(startRead(f),p.Base)
 const vmoff int64=253024*2048
 const vmsize int64=53108
 const vmcap=688*2048
 v:=systemArchive(systemRead(f,vmoff,vmsize,vmcap),p.VM)
 c:=systemResource(readAt(f,charOff,102176),p.External["CHAR.DAT"])
 const dunoff int64=282880*2048
 d:=systemResource(readAt(f,dunoff,13208),p.External["DUNGEON.DAT"])
 const elfoff int64=859052032
 elf:=systemResource(readAt(f,elfoff,3713152),p.ELF)
 update("Integrando banco textual ampliado RC13B...",91)
 startWrite(f,b);systemWrite(f,vmoff,vmsize,vmcap,v);writeAt(f,charOff,c);writeAt(f,dunoff,d);writeAt(f,elfoff,elf)
 must(f.Sync()==nil,"Sincronización RC13B")
 h,e=hashFile(f);must(e==nil&&h==p.Target,"ISO RC13B final")
 q:=map[string]any{"version":"RC13B experimental","output_sha256":h,"base_start":p.Base.After,"vm_start":p.VM.After,"elf_sha256":p.ELF.After,"bank_rows":1624,"runtime_certified":false,"release_allowed":false}
 j,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e};return os.WriteFile(reportPath,j,0600)
}
func ApplyBankDLC14(path string,index int)(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13B DLC %d: %v",index,v)}}()
 p:=loadBank14();var v *sysDLC
 for i:=range p.DLC{if index>=p.DLC[i].First&&index<p.DLC[i].Last{must(v==nil,"DLC duplicado");v=&p.DLC[i]}}
 must(v!=nil,"Variante DLC ausente")
 b,e:=os.ReadFile(path);if e!=nil{return e}
 must(sum(b)==v.Input&&len(b)>=16&&string(b[:8])=="NISPACK\x00","DLC de entrada RC13B")
 cnt:=le(b[12:]);must(cnt>0&&cnt<1000&&16+44*cnt<=len(b),"Directorio DLC")
 o,n,at:=0,0,0
 for i:=0;i<cnt;i++{a:=16+i*44;nm:=string(bytes.SplitN(b[a:a+32],[]byte{0},2)[0]);if nm=="start_jp.lzs"{must(at==0,"START duplicado");o,n,at=le(b[a+32:]),le(b[a+36:]),a}}
 must(at>0&&o>=16+44*cnt&&o+n==len(b),"START DLC no terminal")
 z:=systemArchive(b[o:],v.Start)
 out:=append(append([]byte(nil),b[:o]...),z...);put(out[at+36:],len(z))
 must(sum(out)==v.Output,"DLC de salida RC13B")
 return os.WriteFile(path,out,0600)
}
