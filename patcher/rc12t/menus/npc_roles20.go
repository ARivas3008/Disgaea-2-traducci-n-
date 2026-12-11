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

//go:embed npc_roles20_plan.json
var npcRoles20Data []byte
type roles20Plan struct {
 SourceISO string `json:"source_iso"`
 TargetISO string `json:"target_iso"`
 SourceELF string `json:"source_elf"`
 TargetELF string `json:"target_elf"`
 OldSize int `json:"old_segment_size"`
 NewSize int `json:"new_segment_size"`
 ResidentOff int `json:"resident_offset"`
 ResidentHex string `json:"resident_hex"`
 ResidentSHA string `json:"resident_sha256"`
 Patches [][]json.RawMessage `json:"patches"`
}
func buildRoles20(old []byte)[]byte{
 var p roles20Plan
 must(json.Unmarshal(npcRoles20Data,&p)==nil&&len(p.Patches)==3,"Plan P06")
 must(sum(old)==p.SourceELF&&len(old)==3713152,"EBOOT P05 exacto")
 r,e:=hex.DecodeString(p.ResidentHex);must(e==nil&&len(r)==472&&sum(r)==p.ResidentSHA,"Código P06")
 ph:=int(binary.LittleEndian.Uint32(old[28:]));seg:=ph+64
 fo:=int(binary.LittleEndian.Uint32(old[seg+4:]));sz:=int(binary.LittleEndian.Uint32(old[seg+16:]))
 must(fo==0x18a4d0&&sz==p.OldSize&&p.ResidentOff==fo+((sz+3)&^3)&&p.NewSize==p.ResidentOff+len(r)-fo&&p.ResidentOff+len(r)<0x18f000,"Capacidad residente P06")
 for _,v:=range old[fo+sz:p.ResidentOff+len(r)]{must(v==0,"Espacio residente ocupado")}
 b:=spacingEdits(old,p.Patches)
 copy(b[p.ResidentOff:],r)
 binary.LittleEndian.PutUint32(b[seg+16:],uint32(p.NewSize))
 binary.LittleEndian.PutUint32(b[seg+20:],uint32(p.NewSize))
 must(bytes.Equal(b[0x18f000:],old[0x18f000:])&&sum(b)==p.TargetELF,"EBOOT P06")
 return b
}
func ApplyNPCRoles20(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P06: %v",v)}}()
 if update==nil{update=func(string,int){}}
 var p roles20Plan;must(json.Unmarshal(npcRoles20Data,&p)==nil,"Plan P06")
 f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.SourceISO,"ISO P05 exacta")
 const eo int64=859052032
 b:=buildRoles20(readAt(f,eo,3713152))
 update("Restaurando los oficios completos en las fichas...",95)
 writeAt(f,eo,b);must(f.Sync()==nil,"Sincronización P06")
 h,e=hashFile(f);must(e==nil&&h==p.TargetISO,"ISO P06 final")
 q:=map[string]any{"version":"RC13D-P06 experimental","output_sha256":h,"roles":8,"renderer_calls":3,"runtime_certified":false,"release_allowed":false}
 z,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e};return os.WriteFile(reportPath,z,0600)
}
