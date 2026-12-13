package menus
import("os";"testing")
func TestHot22(t *testing.T){
 path:=os.Getenv("D2_P07_ELF");if path==""{t.Skip("private exact P07 ELF")}
 b,e:=os.ReadFile(path);if e!=nil{t.Fatal(e)}
 p:=loadHot22();if sum(buildHot22(b,p))!=p.TargetELF{t.Fatal("target")}
 b[0]^=1
 defer func(){if recover()==nil{t.Error("corrupt input accepted")}}()
 buildHot22(b,p)
}
