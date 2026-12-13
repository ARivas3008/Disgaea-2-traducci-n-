package menus
import("encoding/json";"fmt";"os")
// ApplyCompactISO21 integrates P07 only on the verified private staging ISO.
func ApplyCompactISO21(iso,report string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P07: %v",v)}}()
 f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 p:=loadCompact21();h,e:=hashFile(f);must(e==nil&&h==p.SourceISO,"ISO P06 exacta")
 s:=buildCompact21(startRead(f))
 if update!=nil{update("Integrando etiquetas P07...",95)}
 startWrite(f,s);must(f.Sync()==nil,"Sincronizacion")
 h,e=hashFile(f);must(e==nil&&h=="3f0615a28386c9294805eec78f4bf6fb0c9884f6a0aad4057c35a79283c1955e","ISO P07 final")
 b,e:=json.MarshalIndent(map[string]any{"version":"RC13D-P07","output_sha256":h,"runtime_certified":false},"","  ");if e!=nil{return e};return os.WriteFile(report,b,0600)
}
