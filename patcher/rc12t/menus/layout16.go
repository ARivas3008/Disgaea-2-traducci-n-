package menus

import (
 "bytes"
 _ "embed"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "os"
)

//go:embed layout16_plan.json
var layout16Data []byte
type pin16 struct {
 Before string `json:"before"`
 After string `json:"after"`
 Size int `json:"size"`
}
type dlc16 struct {
 First int `json:"first"`
 Last int `json:"last"`
 Before string `json:"before"`
 After string `json:"after"`
 StartBefore string `json:"start_before"`
 StartAfter string `json:"start_after"`
 StartSize int `json:"start_size"`
 CharBefore string `json:"char_before"`
 CharAfter string `json:"char_after"`
}
type plan16 struct {
 Source string `json:"source_iso"`
 Target string `json:"target_iso"`
 Start pin16 `json:"start"`
 VM pin16 `json:"vm"`
 DB pin16 `json:"db"`
 Char pin16 `json:"char"`
 Outer pin16 `json:"outer"`
 Zukan pin16 `json:"zukan"`
 ELF pin16 `json:"elf"`
 Labels [][]json.RawMessage `json:"labels"`
 Roles [][]string `json:"roles"`
 ZukanRows [][]json.RawMessage `json:"zukan_rows"`
 ELFEdits [][]json.RawMessage `json:"elf_edits"`
 DLC []dlc16 `json:"dlc"`
}
func load16()plan16{
 var p plan16
 must(json.Unmarshal(layout16Data,&p)==nil&&len(p.Labels)==18&&len(p.Roles)==8&&len(p.ZukanRows)==8&&len(p.DLC)==5,"Plan RC13D")
 return p
}
func num16(x json.RawMessage)int{var n int;must(json.Unmarshal(x,&n)==nil,"Índice RC13D");return n}
func hex16(s string)[]byte{b,e:=hex.DecodeString(s);must(e==nil&&len(b)>0,"Hex RC13D");return b}
func hx16(x json.RawMessage)[]byte{var s string;must(json.Unmarshal(x,&s)==nil,"Hex JSON");return hex16(s)}
func db16(b []byte,p plan16)[]byte{
 must(sum(b)==p.DB.Before,"DB RC13C")
 vals:=[][]byte{};for _,v:=range bytes.Split(b[8:],[]byte{0}){if len(v)>0{vals=append(vals,v)}}
 must(len(vals)==1105,"Inventario DB")
 seen:=map[int]bool{}
 for _,r:=range p.Labels{
  must(len(r)==3,"Etiqueta RC13D");i:=num16(r[0]);v:=hx16(r[2])
  must(i>=0&&i<len(vals)&&!seen[i]&&bytes.Equal(vals[i],hx16(r[1]))&&!bytes.Contains(v,[]byte{0}),"Preimagen etiqueta")
  seen[i]=true;vals[i]=v
 }
 o:=append([]byte(nil),b[:8]...)
 for _,v:=range vals{o=append(o,v...);o=append(o,0,0)}
 o=append(o,make([]byte,(-len(o))&15)...)
 must(sum(o)==p.DB.After,"DB RC13D");return o
}
func role16(b []byte,p plan16,hash pin16,stride,count,expected int)[]byte{
 must(sum(b)==hash.Before&&len(b)==8+stride*count,"Tabla de personajes RC13C")
 r:=map[string][]byte{}
 for _,v:=range p.Roles{must(len(v)==2,"Oficio RC13D");x,y:=hex16(v[0]),hex16(v[1]);must(len(y)<=19&&!bytes.Contains(y,[]byte{0}),"Oficio largo");r[string(x)]=y}
 o:=append([]byte(nil),b...);changed:=0
 for i:=0;i<count;i++{off:=8+i*stride+23;field:=b[off:off+23];old:=bytes.SplitN(field,[]byte{0},2)[0]
  if v,ok:=r[string(old)];ok{clear(o[off:off+23]);copy(o[off:],v);changed++}
 }
 must(changed==expected&&sum(o)==hash.After,"Tabla de personajes RC13D");return o
}
func zukan16(b []byte,p plan16)[]byte{
 must(sum(b)==p.Zukan.Before,"Enciclopedia RC13C")
 o:=append([]byte(nil),b...);last:=0
 for _,r:=range p.ZukanRows{must(len(r)==3,"Fila enciclopedia");off,n:=num16(r[0]),num16(r[1]);v:=hx16(r[2]);must(off>=last&&off+n<=len(o)&&n==len(v),"Capacidad enciclopedia");copy(o[off:],v);last=off+n}
 must(sum(o)==p.Zukan.After,"Enciclopedia RC13D");return o
}
func start16(s []byte,p plan16,sp,cp pin16)[]byte{
 must(sum(s)==sp.Before,"START RC13C")
 raw:=decode(s)
 o:=compress(rebuild(raw,map[string][]byte{"InProgramTxtDB.dat":db16(get(raw,"InProgramTxtDB.dat"),p),"char.dat":role16(get(raw,"char.dat"),p,cp,246,500,20)}),s)
 must(len(o)==sp.Size&&sum(o)==sp.After,"START RC13D");return o
}
func ApplyLayout16(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P02: %v",v)}}()
 if update==nil{update=func(string,int){}}
 p:=load16();f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.Source,"ISO RC13D-P01 exacta")
 s:=start16(startRead(f),p,p.Start,p.Char)
 const vmoff int64=518193152
 const vmsize int64=53108
 const vmcap=688*2048
 v:=systemRead(f,vmoff,vmsize,vmcap);must(sum(v)==p.VM.Before,"VM RC13C")
 raw:=decode(v);vv:=compress(rebuild(raw,map[string][]byte{"zukan.dat":zukan16(get(raw,"zukan.dat"),p)}),v)
 must(len(vv)==p.VM.Size&&sum(vv)==p.VM.After,"VM RC13D")
 c:=role16(readAt(f,charOff,102176),p,p.Outer,258,396,16)
 const elfoff int64=859052032
 elf:=readAt(f,elfoff,3713152);must(sum(elf)==p.ELF.Before,"EBOOT P01")
 ee:=spacingEdits(elf,p.ELFEdits);must(sum(ee)==p.ELF.After&&bytes.Equal(ee[0x1c0000:],elf[0x1c0000:]),"EBOOT RC13D")
 update("Ajustando menús y límite de filas de diálogo...",94)
 startWrite(f,s);systemWrite(f,vmoff,vmsize,vmcap,vv);writeAt(f,charOff,c);writeAt(f,elfoff,ee)
 must(f.Sync()==nil,"Sincronización")
 h,e=hashFile(f);must(e==nil&&h==p.Target,"ISO RC13D final")
 q:=map[string]any{"version":"RC13D-P02 experimental","output_sha256":h,"menu_labels":18,"inner_roles":20,"outer_roles":16,"encyclopedia_entries_reflowed":1,"max_dialogue_rows":3,"runtime_certified":false,"release_allowed":false}
 b,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e};return os.WriteFile(reportPath,b,0600)
}
func ApplyLayoutDLC16(path string,index int)(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D DLC %d: %v",index,v)}}()
 p:=load16();var v *dlc16
 for i:=range p.DLC{if index>=p.DLC[i].First&&index<p.DLC[i].Last{must(v==nil,"DLC duplicado");v=&p.DLC[i]}}
 must(v!=nil,"Variante DLC ausente")
 b,e:=os.ReadFile(path);if e!=nil{return e}
 must(sum(b)==v.Before&&len(b)>=16&&string(b[:8])=="NISPACK\x00","DLC RC13C")
 cnt:=le(b[12:]);must(cnt>0&&cnt<1000&&16+44*cnt<=len(b),"Directorio DLC")
 o,n,at:=0,0,0
 for i:=0;i<cnt;i++{a:=16+i*44;nm:=string(bytes.SplitN(b[a:a+32],[]byte{0},2)[0]);if nm=="start_jp.lzs"{must(at==0,"START duplicado");o,n,at=le(b[a+32:]),le(b[a+36:]),a}}
 must(at>0&&o>=16+44*cnt&&o+n==len(b),"START DLC no terminal")
 z:=start16(b[o:],p,pin16{v.StartBefore,v.StartAfter,v.StartSize},pin16{Before:v.CharBefore,After:v.CharAfter})
 out:=append(append([]byte(nil),b[:o]...),z...);put(out[at+36:],len(z))
 must(sum(out)==v.After,"DLC RC13D final")
 return os.WriteFile(path,out,0600)
}
