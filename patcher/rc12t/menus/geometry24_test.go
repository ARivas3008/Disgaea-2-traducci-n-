package menus
import("os";"testing")
func TestGeometry24(t *testing.T){
 path:=os.Getenv("D2_P11_ELF");if path==""{t.Skip("private exact P11 ELF")}
 b,e:=os.ReadFile(path);if e!=nil{t.Fatal(e)}
 p:=loadGeometry24();if sum(buildGeometry24(b,p))!=p.TargetELF{t.Fatal("target")}
 b[0]^=1
 defer func(){if recover()==nil{t.Error("corrupt input accepted")}}()
 buildGeometry24(b,p)
}
