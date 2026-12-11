package menus

import (
 "bytes"
 _ "embed"
 "encoding/binary"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "os"
)

//go:embed description_pages19_plan.json
var pages19Data []byte

type pages19Plan struct {
 InputISO string `json:"input_iso"`
 OutputISO string `json:"output_iso"`
 InputELF string `json:"input_elf"`
 OutputELF string `json:"output_elf"`
 ResidentOffset int `json:"resident_offset"`
 ResidentHex string `json:"resident_hex"`
 ResidentSHA string `json:"resident_sha256"`
 PageOffset int `json:"page_offset"`
 PageSHA string `json:"page_sha256"`
 Patches [][]json.RawMessage `json:"patches"`
 Rows [][]string `json:"rows"`
}
func buildPages19(old []byte)[]byte{
 var p pages19Plan
 must(json.Unmarshal(pages19Data,&p)==nil&&len(p.Rows)==39&&len(p.Patches)==6,"Plan P05")
 must(sum(old)==p.InputELF,"EBOOT P04 exacto")
 bank:=make([]byte,39*16*64)
 for i,rows:=range p.Rows{
  must(len(rows)>=10&&len(rows)<=13,"Número de filas")
  for j,h:=range rows{
   b,e:=hex.DecodeString(h);must(e==nil&&len(b)>0&&len(b)<64&&!bytes.Contains(b,[]byte{0}),"Fila de descripción")
   copy(bank[(16*i+j)*64:],b)
  }
 }
 must(sum(bank)==p.PageSHA&&p.PageOffset==0x236000&&p.PageOffset+len(bank)<=0x240000,"Banco P05")
 r,e:=hex.DecodeString(p.ResidentHex);must(e==nil&&len(r)==1058&&sum(r)==p.ResidentSHA,"Código P05")
 b:=spacingEdits(old,p.Patches)
 ph:=int(binary.LittleEndian.Uint32(old[28:]));seg:=ph+64
 fo:=int(binary.LittleEndian.Uint32(old[seg+4:]));sz:=int(binary.LittleEndian.Uint32(old[seg+16:]))
 must(fo==0x18a4d0&&sz==0x37b8&&fo+sz==p.ResidentOffset&&p.ResidentOffset+len(r)<0x18f000,"Capacidad residente P05")
 for _,v:=range old[p.ResidentOffset:p.ResidentOffset+len(r)]{must(v==0,"Espacio residente ocupado")}
 for _,v:=range old[p.PageOffset:p.PageOffset+len(bank)]{must(v==0,"Espacio de páginas ocupado")}
 copy(b[p.ResidentOffset:],r);copy(b[p.PageOffset:],bank)
 binary.LittleEndian.PutUint32(b[seg+16:],uint32(sz+len(r)))
 binary.LittleEndian.PutUint32(b[seg+20:],uint32(sz+len(r)))
 must(bytes.Equal(b[0x1c0000:0x236000],old[0x1c0000:0x236000])&&bytes.Equal(b[0x240000:],old[0x240000:]),"Bancos narrativos")
 must(sum(b)==p.OutputELF,"EBOOT P05")
 return b
}
func ApplyDescriptionPages19(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P05: %v",v)}}()
 if update==nil{update=func(string,int){}}
 var p pages19Plan;must(json.Unmarshal(pages19Data,&p)==nil,"Plan P05")
 f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h==p.InputISO,"ISO P04 exacta")
 const eo int64=859052032
 b:=buildPages19(readAt(f,eo,3713152))
 update("Integrando dos páginas por descripción...",95)
 writeAt(f,eo,b);must(f.Sync()==nil,"Sincronización P05")
 h,e=hashFile(f);must(e==nil&&h==p.OutputISO,"ISO P05 final")
 q:=map[string]any{"version":"RC13D-P05 experimental","output_sha256":h,"descriptions":39,"pages":78,"runtime_certified":false,"release_allowed":false}
 z,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e};return os.WriteFile(reportPath,z,0600)
}
