package menus

import (
 "bytes"
 _ "embed"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "os"
)

//go:embed compact21_plan.json
var compact21Data []byte
type compact21Label struct {
 ID int `json:"id"`
 Before string `json:"before"`
 After string `json:"after"`
}
type compact21Plan struct {
 SourceISO string `json:"source_iso"`
 StartBefore string `json:"start_before"`
 StartAfter string `json:"start_after"`
 StartSize int `json:"start_size"`
 DBBefore string `json:"db_before"`
 DBAfter string `json:"db_after"`
 Labels []compact21Label `json:"labels"`
 DLC []dlc16 `json:"dlc"`
}
func loadCompact21()compact21Plan{
 var p compact21Plan
 must(json.Unmarshal(compact21Data,&p)==nil&&len(p.Labels)==4&&len(p.DLC)==5,"Plan P07")
 return p
}
func compactDB21(b []byte,p compact21Plan)[]byte{
 must(sum(b)==p.DBBefore,"DB P06 exacta")
 v:=[][]byte{};for _,x:=range bytes.Split(b[8:],[]byte{0}){if len(x)>0{v=append(v,x)}}
 must(len(v)==1105,"Inventario DB")
 seen:=map[int]bool{}
 for _,x:=range p.Labels{
  a,e:=hex.DecodeString(x.Before);must(e==nil,"Preimagen")
  z,e:=hex.DecodeString(x.After);must(e==nil&&len(z)>0&&!bytes.Contains(z,[]byte{0}),"Etiqueta")
  must(x.ID>=0&&x.ID<len(v)&&!seen[x.ID]&&bytes.Equal(v[x.ID],a),"ID o texto P06 incorrecto")
  seen[x.ID]=true;v[x.ID]=z
 }
 o:=append([]byte(nil),b[:8]...)
 for _,x:=range v{o=append(o,x...);o=append(o,0,0)}
 o=append(o,make([]byte,(-len(o))&15)...)
 must(sum(o)==p.DBAfter,"DB P07")
 return o
}
func compactStart21(s []byte,p compact21Plan,pre,post string,size int)[]byte{
 must(sum(s)==pre,"START P06 exacto")
 raw:=decode(s)
 o:=compress(rebuild(raw,map[string][]byte{"InProgramTxtDB.dat":compactDB21(get(raw,"InProgramTxtDB.dat"),p)}),s)
 must(len(o)==size&&sum(o)==post,"START P07")
 return o
}
func buildCompact21(s []byte)[]byte{
 p:=loadCompact21();return compactStart21(s,p,p.StartBefore,p.StartAfter,p.StartSize)
}
func buildCompactDLC21(b []byte,index int)[]byte{
 p:=loadCompact21();var v *dlc16
 for i:=range p.DLC{if index>=p.DLC[i].First&&index<p.DLC[i].Last{must(v==nil,"DLC duplicado");v=&p.DLC[i]}}
 must(v!=nil&&sum(b)==v.Before&&len(b)>=16&&string(b[:8])=="NISPACK\x00","DLC P06")
 cnt:=le(b[12:]);must(cnt>0&&cnt<1000&&16+44*cnt<=len(b),"Directorio DLC")
 o,n,at:=0,0,0
 for i:=0;i<cnt;i++{a:=16+i*44;nm:=string(bytes.SplitN(b[a:a+32],[]byte{0},2)[0]);if nm=="start_jp.lzs"{must(at==0,"START duplicado");o,n,at=le(b[a+32:]),le(b[a+36:]),a}}
 must(at>0&&o>=16+44*cnt&&o+n==len(b),"START DLC no terminal")
 z:=compactStart21(b[o:],p,v.StartBefore,v.StartAfter,v.StartSize)
 out:=append(append([]byte(nil),b[:o]...),z...);put(out[at+36:],len(z))
 must(sum(out)==v.After,"DLC P07")
 return out
}
// ApplyCompactDLC21 may be called only on an exact P06 private staging DLC.
// The main installer is intentionally not advanced until a full original ISO is available.
func ApplyCompactDLC21(path string,index int)(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P07 DLC %d: %v",index,v)}}()
 b,e:=os.ReadFile(path);if e!=nil{return e}
 out:=buildCompactDLC21(b,index)
 return os.WriteFile(path,out,0600)
}
