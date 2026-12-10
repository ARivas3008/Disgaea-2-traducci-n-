package menus
import (
 "bytes"
 "compress/gzip"
 _ "embed"
 "encoding/base64"
 "encoding/json"
 "fmt"
 "io"
 "os"
)
//go:embed optical_y_plan.json
var opticalYPlan []byte
type opticalYManifest struct {
 InputISO string `json:"input_iso"`
 OutputISO string `json:"output_iso"`
 InputStart string `json:"input_start"`
 OutputStart string `json:"output_start"`
 InputTexture string `json:"input_texture"`
 OutputTexture string `json:"output_texture"`
 StartSize int `json:"start_size"`
 InputELF string `json:"input_elf"`
 OutputELF string `json:"output_elf"`
 ELFOffset int64 `json:"elf_offset"`
 ELFSize int `json:"elf_size"`
 TableOffset int `json:"table_offset"`
 TableSize int `json:"table_size"`
 InputTable string `json:"input_table"`
 OutputTable string `json:"output_table"`
 TableGzip string `json:"table_gzip_base64"`
 TextureRanges [][]json.RawMessage `json:"texture_ranges"`
 Pairs int `json:"pairs"`
 Adjustments map[string]int `json:"adjustments"`
 ApprovedEvidence string `json:"approved_evidence_sha256"`
}
// ApplyOpticalY installs the approved RC12Y table and mirrored q on the exact V checkpoint.
// Called only on the private temporary installer output. Never edits the source ISO.
func ApplyOpticalY(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC12Y: %v",v)}}()
 if update==nil{update=func(string,int){}}
 var p opticalYManifest
 must(json.Unmarshal(opticalYPlan,&p)==nil&&p.Pairs==5329&&p.TableSize==74*32&&len(p.TextureRanges)>0,"Manifiesto óptico")
 f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.InputISO,"ISO RC12V exacta")
 s:=startRead(f);must(sum(s)==p.InputStart,"START original")
 raw:=decode(s);tex:=get(raw,"FontB0001.txp");must(sum(tex)==p.InputTexture,"Textura original")
 newTex:=spacingEdits(tex,p.TextureRanges);must(sum(newTex)==p.OutputTexture,"Glifo q")
 rr:=rebuild(raw,map[string][]byte{"FontB0001.txp":newTex})
 zz:=compress(rr,s);must(len(zz)==p.StartSize&&len(zz)<=capStart&&sum(zz)==p.OutputStart,"START RC12Y")
 elf:=readAt(f,p.ELFOffset,p.ELFSize);must(sum(elf)==p.InputELF,"EBOOT RC12V")
 off:=p.TableOffset;must(off>=0&&off<=len(elf)-p.TableSize&&sum(elf[off:off+p.TableSize])==p.InputTable,"Tabla anterior")
 enc,e:=base64.StdEncoding.DecodeString(p.TableGzip);must(e==nil,"Tabla base64")
 g,e:=gzip.NewReader(bytes.NewReader(enc));must(e==nil,"Tabla gzip")
 t,e:=io.ReadAll(io.LimitReader(g,int64(p.TableSize+1)));ce:=g.Close()
 must(e==nil&&ce==nil&&len(t)==p.TableSize&&sum(t)==p.OutputTable,"Tabla aprobada")
 copy(elf[off:],t);must(sum(elf)==p.OutputELF,"EBOOT RC12Y")
 update("Integrando tipografía RC12Y aprobada...",89)
 startWrite(f,zz);writeAt(f,p.ELFOffset,elf);must(f.Sync()==nil,"Sincronización")
 h,e=hashFile(f);must(e==nil&&h==p.OutputISO,"ISO RC12Y final")
 q:=map[string]any{"version":"RC12Y","source_sha256":p.InputISO,"output_sha256":h,"start_sha256":p.OutputStart,"elf_sha256":p.OutputELF,"table_sha256":p.OutputTable,"approved_evidence_sha256":p.ApprovedEvidence,"pairs":p.Pairs,"adjustments":p.Adjustments,"runtime_certified":false,"dlc_optical_modified":false}
 b,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e};return os.WriteFile(reportPath,b,0600)
}
