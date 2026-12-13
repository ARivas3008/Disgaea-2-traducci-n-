package menus

import(
 "bytes"
 _ "embed"
 "encoding/binary"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "os"
)

//go:embed hot22_plan.json
var hot22Data []byte
type hot22Plan struct{
 SourceISO string `json:"source_iso"`
 TargetISO string `json:"target_iso"`
 SourceELF string `json:"source_elf"`
 TargetELF string `json:"target_elf"`
 ResidentOffset int `json:"resident_offset"`
 OldSize int `json:"old_size"`
 NewSize int `json:"new_size"`
 Site int `json:"site"`
 Before string `json:"before"`
 After string `json:"after"`
 Code string `json:"code"`
 IDs []int `json:"ids"`
 PayloadSHA string `json:"payload_sha256"`
}
func loadHot22()hot22Plan{
 var p hot22Plan
 must(json.Unmarshal(hot22Data,&p)==nil&&len(p.IDs)==24,"Plan P10")
 return p
}
func buildHot22(old []byte,p hot22Plan)[]byte{
 must(len(old)==3713152&&sum(old)==p.SourceELF,"EBOOT P07 exacto")
 code,e:=hex.DecodeString(p.Code);must(e==nil&&len(code)==104,"Codigo P10")
 ph:=le(old[28:]);seg:=ph+64
 fo,sz:=le(old[seg+4:]),le(old[seg+16:])
 must(fo==0x18a4d0&&sz==p.OldSize&&le(old[seg+20:])==sz&&fo+sz==p.ResidentOffset,"Segmento P07")
 data:=append([]byte(nil),code...);seen:=map[int]bool{}
 for _,i:=range p.IDs{
  must(i>=0&&i<1630&&!seen[i],"ID P10");seen[i]=true
  o:=0x18f000+i*112;row:=old[o:o+112]
  n:=bytes.IndexByte(row,0);must(n>0&&n<112&&!bytes.Contains(row[:n],[]byte("~@")),"Fila P10")
  for _,b:=range row[n:]{must(b==0,"Relleno P10")}
  var key [4]byte;binary.LittleEndian.PutUint32(key[:],uint32(o))
  data=append(data,key[:]...);data=append(data,row...)
 }
 must(sum(data)==p.PayloadSHA&&sz+len(data)==p.NewSize&&p.ResidentOffset+len(data)<0x18f000,"Capacidad P10")
 for _,b:=range old[p.ResidentOffset:p.ResidentOffset+len(data)]{must(b==0,"Extension ocupada")}
 a,e:=hex.DecodeString(p.Before);must(e==nil&&len(a)==8&&bytes.Equal(old[p.Site:p.Site+8],a),"Preimagen P10")
 b,e:=hex.DecodeString(p.After);must(e==nil&&len(b)==8,"Salto P10")
 out:=append([]byte(nil),old...);copy(out[p.Site:],b);copy(out[p.ResidentOffset:],data)
 put(out[seg+16:],p.NewSize);put(out[seg+20:],p.NewSize)
 must(bytes.Equal(out[0x18f000:],old[0x18f000:])&&sum(out)==p.TargetELF,"EBOOT P10")
 return out
}
// ApplyHot22 uses immutable exact rows, with no shared mutable cache.
func ApplyHot22(iso,report string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P10: %v",v)}}()
 p:=loadHot22();f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.SourceISO,"ISO P07 exacta")
 const eo int64=859052032
 b:=buildHot22(readAt(f,eo,3713152),p)
 if update!=nil{update("Integrando banco residente inmutable...",96)}
 writeAt(f,eo,b);must(f.Sync()==nil,"Sincronizacion P10")
 h,e=hashFile(f);must(e==nil&&h==p.TargetISO,"ISO P10 final")
 q,e:=json.MarshalIndent(map[string]any{"version":"RC13D-P10 experimental","output_sha256":h,"immutable_rows":24,"runtime_certified":false,"release_allowed":false},"","  ")
 if e!=nil{return e};return os.WriteFile(report,q,0600)
}
