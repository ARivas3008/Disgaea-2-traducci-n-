package menus
import("os";"testing")
func TestToggle25(t *testing.T){
 path:=os.Getenv("D2_P13_ELF");if path==""{t.Skip("private exact P13 ELF")}
 b,e:=os.ReadFile(path);if e!=nil{t.Fatal(e)}
 p:=loadToggle25();if sum(buildToggle25(b,p))!=p.TargetELF{t.Fatal("target")}
 b[0]^=1
 defer func(){if recover()==nil{t.Error("corrupt input accepted")}}()
 buildToggle25(b,p)
}
