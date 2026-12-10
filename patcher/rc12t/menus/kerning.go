package menus
import(
 "bytes"
 "compress/gzip"
 _ "embed"
 "encoding/base64"
 "encoding/json"
 "fmt"
 "io"
 "os"
)
//go:embed kerning_plan.json
var kerningPlan []byte
type kerningManifest struct {
 InputISO string `json:"input_iso"`
 OutputISO string `json:"output_iso"`
 InputELF string `json:"input_elf"`
 OutputELF string `json:"output_elf"`
 ELFOffset int64 `json:"elf_offset"`
 ELFSize int `json:"elf_size"`
 StartSHA string `json:"start_sha256"`
 Ranges [][]json.RawMessage `json:"ranges"`
 PayloadOffset int `json:"payload_offset"`
 PayloadSize int `json:"payload_size"`
 PayloadSHA string `json:"payload_sha256"`
 PayloadGzip string `json:"payload_gzip_base64"`
 Pairs int `json:"pairs"`
 Adjustments []int `json:"adjustments"`
}
func ApplyKerning(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC12V: %v",v)}}()
 if update==nil{update=func(string,int){}}
 var p kerningManifest
 must(json.Unmarshal(kerningPlan,&p)==nil&&p.Pairs==5329&&len(p.Ranges)==2&&p.PayloadSize==3152,"Manifiesto kerning")
 f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.InputISO,"ISO RC12U exacta")
 must(sum(startRead(f))==p.StartSHA,"START RC12U")
 old:=readAt(f,p.ELFOffset,p.ELFSize);must(sum(old)==p.InputELF,"EBOOT RC12U")
 a:=spacingEdits(old,p.Ranges)
 z,e:=base64.StdEncoding.DecodeString(p.PayloadGzip);must(e==nil,"Tabla base64")
 g,e:=gzip.NewReader(bytes.NewReader(z));must(e==nil,"Tabla comprimida")
 payload,e:=io.ReadAll(io.LimitReader(g,int64(p.PayloadSize+1)));ce:=g.Close()
 must(e==nil&&ce==nil&&len(payload)==p.PayloadSize&&sum(payload)==p.PayloadSHA,"Tabla de pares")
 off:=p.PayloadOffset
 must(off>=0&&off<=len(a)-len(payload),"Rango de tabla")
 for _,b:=range old[off:off+len(payload)]{must(b==0,"Zona de código no vacía")}
 copy(a[off:],payload);must(sum(a)==p.OutputELF,"EBOOT RC12V")
 update("Integrando espaciado óptico por pares...",87)
 writeAt(f,p.ELFOffset,a);must(f.Sync()==nil,"Sincronización")
 h,e=hashFile(f);must(e==nil&&h==p.OutputISO,"ISO RC12V final")
 q:=map[string]any{"version":"RC12V experimental","input_iso":p.InputISO,"output_iso":h,"elf_sha256":p.OutputELF,"start_sha256":p.StartSHA,"pairs":p.Pairs,"adjustments":p.Adjustments,"runtime_certified":false}
 b,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e};return os.WriteFile(reportPath,b,0600)
}
