package menus
import("os";"testing")
func TestLifetime23(t *testing.T){
 path:=os.Getenv("D2_P10_ELF");if path==""{t.Skip("private exact P10 ELF")}
 b,e:=os.ReadFile(path);if e!=nil{t.Fatal(e)}
 p:=loadLifetime23();if sum(buildLifetime23(b,p))!=p.TargetELF{t.Fatal("target")}
 b[0]^=1
 defer func(){if recover()==nil{t.Error("corrupt input accepted")}}()
 buildLifetime23(b,p)
}
