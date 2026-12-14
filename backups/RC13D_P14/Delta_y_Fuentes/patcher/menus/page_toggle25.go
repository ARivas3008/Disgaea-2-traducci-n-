package menus

import(
 "bytes"
 _ "embed"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "os"
)

//go:embed page_toggle25_plan.json
var toggle25Data []byte
type toggle25Plan struct{
 SourceISO string `json:"source_iso"`
 TargetISO string `json:"target_iso"`
 SourceELF string `json:"source_elf"`
 TargetELF string `json:"target_elf"`
 ResidentOffset int `json:"resident_offset"`
 OldSize int `json:"old_size"`
 NewSize int `json:"new_size"`
 Payload string `json:"payload"`
 Patches [][]json.RawMessage `json:"patches"`
}
func loadToggle25()toggle25Plan{
 var p toggle25Plan
 must(json.Unmarshal(toggle25Data,&p)==nil&&len(p.Patches)==5,"Plan P14")
 return p
}
func buildToggle25(old []byte,p toggle25Plan)[]byte{
 must(len(old)==3713152&&sum(old)==p.SourceELF,"EBOOT P13 exacto")
 data,e:=hex.DecodeString(p.Payload);must(e==nil&&len(data)==308,"Codigo P14")
 ph:=le(old[28:]);seg:=ph+64
 fo,sz:=le(old[seg+4:]),le(old[seg+16:])
 must(fo==0x18a4d0&&le(old[seg+8:])==0x08d41000&&sz==p.OldSize&&le(old[seg+20:])==sz&&fo+sz==p.ResidentOffset,"Segmento P13")
 must(sz+len(data)==p.NewSize&&p.ResidentOffset+len(data)<0x18f000,"Capacidad P14")
 for _,b:=range old[p.ResidentOffset:p.ResidentOffset+len(data)]{must(b==0,"Extension ocupada")}
 out:=spacingEdits(old,p.Patches)
 copy(out[p.ResidentOffset:],data)
 put(out[seg+16:],p.NewSize);put(out[seg+20:],p.NewSize)
 must(bytes.Equal(out[0x18f000:],old[0x18f000:])&&sum(out)==p.TargetELF,"EBOOT P14")
 return out
}
// ApplyPageToggle25 implements native single-press paging and resets selection state.
func ApplyPageToggle25(iso,report string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P14: %v",v)}}()
 p:=loadToggle25();f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.SourceISO,"ISO P13 exacta")
 const eo int64=859052032
 b:=buildToggle25(readAt(f,eo,3713152),p)
 if update!=nil{update("Integrando cambio de pagina por pulsacion y sonido nativo...",97)}
 writeAt(f,eo,b);must(f.Sync()==nil,"Sincronizacion P14")
 h,e=hashFile(f);must(e==nil&&h==p.TargetISO,"ISO P14 final")
 q,e:=json.MarshalIndent(map[string]any{"version":"RC13D-P14 experimental","output_sha256":h,"page_toggle":true,"reset_on_selection":true,"sound_id":9,"runtime_certified":false,"release_allowed":false},"","  ")
 if e!=nil{return e};return os.WriteFile(report,q,0600)
}
