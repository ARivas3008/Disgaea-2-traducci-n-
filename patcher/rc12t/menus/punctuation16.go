package menus

import (
 "bytes"
 "encoding/json"
 "fmt"
 "os"
)

// ApplyPunctuation16 is a guarded RC13D-P01 phase for the cumulative installer.
// Only call on the private staging ISO after RC13C. It does not change the font,
// text corpus or DLC payloads. Visual regression in other renderers is pending.
func ApplyPunctuation16(iso, reportPath string, update func(string,int)) (err error) {
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P01: %v",v)}}()
 if update==nil{update=func(string,int){}}
 f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f)
 must(e==nil&&h=="fde23f09a9f30d5f2d997dacd1e8ab4d2126bc9f63924eecff8df71f92b31c65","ISO RC13C exacta")
 const off int64=859731136
 must(bytes.Equal(readAt(f,off,4),[]byte{0x2e,0,0x42,0x2a}),"Preimagen MIPS RC13D")
 update("Corrigiendo lectura de signos ASCII...",93)
 writeAt(f,off,[]byte{0x21,0,0x42,0x2a})
 must(f.Sync()==nil,"Sincronización RC13D")
 h,e=hashFile(f)
 must(e==nil&&h=="5ddaf32e2ff81472e62c27cab2c6af9da1a8b89c1673871a8e27dc34a89590cc","ISO RC13D-P01 final")
 q:=map[string]any{"version":"RC13D-P01 diagnostic","output_sha256":h,"changed_bytes":1,"verified_probe":"parentheses labels in PPSSPP","all_layouts_certified":false,"release_allowed":false}
 b,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e};return os.WriteFile(reportPath,b,0600)
}
