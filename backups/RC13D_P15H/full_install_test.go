package main
import("os";"testing";"path/filepath")
func TestFullOriginalInstall(t *testing.T){
 original:=os.Getenv("D2_ORIGINAL");out:=os.Getenv("D2_OUTPUT")
 if original==""||out==""{t.Skip("original ISO and output directory required")}
 result,err:=runPatch(original,"",out,func(s string,p int){t.Logf("%d %s",p,s)})
 if err!=nil{t.Fatal(err)}
 f,e:=os.Open(filepath.Join(result,"Disgaea 2 - Espanol.iso"));if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15HSHA{t.Fatal("ISO output SHA mismatch")}
 t.Log(result)
}
