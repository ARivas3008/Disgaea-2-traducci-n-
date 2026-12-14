package menus

import(
 "bytes"
 _ "embed"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "os"
)

//go:embed geometry24_plan.json
var geometry24Data []byte
type geometry24Edit struct{
 Site string `json:"site"`
 Offset int `json:"offset"`
 ID int `json:"id"`
 Pixels int `json:"pixels"`
 Group string `json:"group"`
 Before string `json:"before"`
 After string `json:"after"`
}
type geometry24Plan struct{
 SourceISO string `json:"source_iso"`
 TargetISO string `json:"target_iso"`
 SourceELF string `json:"source_elf"`
 TargetELF string `json:"target_elf"`
 Patches []geometry24Edit `json:"patches"`
}
func loadGeometry24()geometry24Plan{
 var p geometry24Plan
 must(json.Unmarshal(geometry24Data,&p)==nil&&len(p.Patches)==12,"Plan P13")
 return p
}
func buildGeometry24(old []byte,p geometry24Plan)[]byte{
 must(len(old)==3713152&&sum(old)==p.SourceELF,"EBOOT P11 exacto")
 out:=append([]byte(nil),old...)
 seen:=map[int]bool{}
 for _,x:=range p.Patches{
  o:=x.Offset
  must(o>=92&&o+8<=0x162000&&o%4==0&&!seen[o]&&x.ID>=0&&x.ID<1105&&x.Pixels>0&&x.Pixels<=448,"Sitio P13")
  seen[o]=true
  a,e:=hex.DecodeString(x.Before);must(e==nil&&len(a)==8&&bytes.Equal(old[o:o+8],a),"Preimagen P13")
  b,e:=hex.DecodeString(x.After);must(e==nil&&len(b)==8,"Delta P13")
  must(le(old[o-8:])==0xe244856&&le(old[o-4:])==0x24040000+x.ID&&le(old[o:])==0x0e2448e8&&le(old[o+4:])==0x00402021,"Lookup y medidor P13")
  must(le(b)==0x00402021&&le(b[4:])==0x24020000+x.Pixels,"Inmediato P13")
  copy(out[o:o+8],b)
 }
 must(bytes.Equal(out[0x162000:],old[0x162000:])&&sum(out)==p.TargetELF,"EBOOT P13")
 return out
}
// ApplyGeometry24 changes only verified constant-label FontB geometry.
func ApplyGeometry24(iso,report string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P13: %v",v)}}()
 p:=loadGeometry24();f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.SourceISO,"ISO P11 exacta")
 const eo int64=859052032
 b:=buildGeometry24(readAt(f,eo,3713152),p)
 if update!=nil{update("Ajustando geometria de doce mediciones FontB...",97)}
 writeAt(f,eo,b);must(f.Sync()==nil,"Sincronizacion P13")
 h,e=hashFile(f);must(e==nil&&h==p.TargetISO,"ISO P13 final")
 q,e:=json.MarshalIndent(map[string]any{"version":"RC13D-P13 experimental","output_sha256":h,"fixed_width_sites":12,"runtime_certified":false,"release_allowed":false},"","  ")
 if e!=nil{return e};return os.WriteFile(report,q,0600)
}
