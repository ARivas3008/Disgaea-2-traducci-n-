package menus

import(
 "bytes"
 _ "embed"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "os"
)

//go:embed lifetime23_plan.json
var lifetime23Data []byte
type lifetime23Plan struct{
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
}
func loadLifetime23()lifetime23Plan{
 var p lifetime23Plan
 must(json.Unmarshal(lifetime23Data,&p)==nil,"Plan P11")
 return p
}
func buildLifetime23(old []byte,p lifetime23Plan)[]byte{
 must(len(old)==3713152&&sum(old)==p.SourceELF,"EBOOT P10 exacto")
 code,e:=hex.DecodeString(p.Code);must(e==nil&&len(code)==144,"Codigo P11")
 ph:=le(old[28:]);seg:=ph+64
 fo,sz:=le(old[seg+4:]),le(old[seg+16:])
 must(fo==0x18a4d0&&le(old[seg+8:])==0x08d41000&&sz==p.OldSize&&le(old[seg+20:])==sz&&fo+sz==p.ResidentOffset,"Segmento P10")
 must(sz+len(code)==p.NewSize&&p.ResidentOffset+len(code)<0x18f000,"Capacidad P11")
 for _,b:=range old[p.ResidentOffset:p.ResidentOffset+len(code)]{must(b==0,"Extension ocupada")}
 a,e:=hex.DecodeString(p.Before);must(e==nil&&len(a)==8&&bytes.Equal(old[p.Site:p.Site+8],a),"Preimagen P11")
 b,e:=hex.DecodeString(p.After);must(e==nil&&len(b)==8,"Salto P11")
 out:=append([]byte(nil),old...);copy(out[p.Site:],b);copy(out[p.ResidentOffset:],code)
 put(out[seg+16:],p.NewSize);put(out[seg+20:],p.NewSize)
 must(bytes.Equal(out[0x18f000:],old[0x18f000:])&&sum(out)==p.TargetELF,"EBOOT P11")
 return out
}
// ApplyLifetime23 retires only the owner of an authoritative new event cursor.
func ApplyLifetime23(iso,report string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P11: %v",v)}}()
 p:=loadLifetime23();f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.SourceISO,"ISO P10 exacta")
 const eo int64=859052032
 b:=buildLifetime23(readAt(f,eo,3713152),p)
 if update!=nil{update("Invalidando contexto anterior al iniciar evento...",97)}
 writeAt(f,eo,b);must(f.Sync()==nil,"Sincronizacion P11")
 h,e=hashFile(f);must(e==nil&&h==p.TargetISO,"ISO P11 final")
 q,e:=json.MarshalIndent(map[string]any{"version":"RC13D-P11 experimental","output_sha256":h,"new_event_owner_reset":true,"runtime_certified":false,"release_allowed":false},"","  ")
 if e!=nil{return e};return os.WriteFile(report,q,0600)
}
