package menus

import (
 "bytes"
 _ "embed"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "os"
)

//go:embed spacing_plan.json
var spacingPlan []byte

type spacingResource struct {
 Name string `json:"name"`
 Before string `json:"before"`
 After string `json:"after"`
 Ranges [][]json.RawMessage `json:"ranges"`
}
type spacingManifest struct {
 Version string `json:"version"`
 InputISO string `json:"input_iso"`
 OutputISO string `json:"output_iso"`
 InputStart string `json:"input_start"`
 OutputStart string `json:"output_start"`
 InputRaw string `json:"input_raw"`
 OutputRaw string `json:"output_raw"`
 InputELF string `json:"input_elf"`
 OutputELF string `json:"output_elf"`
 StartSize int `json:"start_size"`
 ELFOffset int64 `json:"elf_offset"`
 ELFSize int `json:"elf_size"`
 Resources []spacingResource `json:"resources"`
 ELFRanges [][]json.RawMessage `json:"elf_ranges"`
}
func spacingEdits(b []byte, edits [][]json.RawMessage) []byte {
 out:=append([]byte(nil),b...);last:=0
 for _,r:=range edits{
  must(len(r)==3,"RC12U rango")
  var off int;var pre,post string
  must(json.Unmarshal(r[0],&off)==nil&&json.Unmarshal(r[1],&pre)==nil&&json.Unmarshal(r[2],&post)==nil,"RC12U rango JSON")
  a,e:=hex.DecodeString(pre);must(e==nil,"RC12U preimagen")
  z,e:=hex.DecodeString(post);must(e==nil&&len(a)>0&&len(a)==len(z),"RC12U longitud")
  must(off>=last&&off<=len(b)-len(a)&&bytes.Equal(b[off:off+len(a)],a),"RC12U conflicto de preimagen")
  copy(out[off:],z);last=off+len(a)
 }
 return out
}
// ApplySpacing is called only on the private installer staging ISO after RC12T.
// Full input/output pins prohibit unrelated changes or a partial final product.
func ApplySpacing(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC12U: %v",v)}}()
 if update==nil{update=func(string,int){}}
 var p spacingManifest
 must(json.Unmarshal(spacingPlan,&p)==nil&&len(p.Resources)==3&&len(p.ELFRanges)==6,"RC12U manifiesto")
 g,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer g.Close()
 h,e:=hashFile(g);must(e==nil&&h==p.InputISO,"ISO RC12T exacta requerida")
 s:=startRead(g);must(sum(s)==p.InputStart,"START RC12T")
 raw:=decode(s);must(sum(raw)==p.InputRaw,"START descomprimido")
 changes:=map[string][]byte{}
 for _,r:=range p.Resources{
  must(r.Name=="fontB.fnt"||r.Name=="fontB.ftd"||r.Name=="FontB0001.txp","Recurso no permitido")
  b:=get(raw,r.Name);must(sum(b)==r.Before,"Fuente original")
  z:=spacingEdits(b,r.Ranges);must(sum(z)==r.After,"Fuente corregida")
  must(changes[r.Name]==nil,"Recurso duplicado");changes[r.Name]=z
 }
 update("Ajustando espaciado nativo de letras y palabras...",85)
 rr:=rebuild(raw,changes);must(sum(rr)==p.OutputRaw,"START corregido")
 zz:=compress(rr,s);must(len(zz)==p.StartSize&&len(zz)<=capStart&&sum(zz)==p.OutputStart,"Compresión RC12U")
 old:=readAt(g,p.ELFOffset,p.ELFSize);must(sum(old)==p.InputELF,"EBOOT RC12T")
 elf:=spacingEdits(old,p.ELFRanges);must(sum(elf)==p.OutputELF,"EBOOT corregido")
 startWrite(g,zz);writeAt(g,p.ELFOffset,elf);must(g.Sync()==nil,"Sincronización RC12U")
 h,e=hashFile(g);must(e==nil&&h==p.OutputISO,"SHA final RC12U")
 report:=map[string]any{"version":"RC12U experimental","input_iso":p.InputISO,"output_iso":h,"start_sha256":p.OutputStart,"elf_sha256":p.OutputELF,"space_advance_native_px":3,"letter_gap_atlas_px":1,"word_gap_atlas_px":4,"dlc_spacing_modified":false,"runtime_certified":false}
 b,e:=json.MarshalIndent(report,"","  ");if e!=nil{return e}
 return os.WriteFile(reportPath,b,0600)
}
