package menus
import("testing";"os";"encoding/json")
func TestNPCRoles20(t *testing.T){
 path:=os.Getenv("D2_P05_ELF");if path==""{t.Skip("P05 private fixture")}
 old,e:=os.ReadFile(path);if e!=nil{t.Fatal(e)}
 var p roles20Plan;if e=json.Unmarshal(npcRoles20Data,&p);e!=nil{t.Fatal(e)}
 out:=buildRoles20(old);if sum(out)!=p.TargetELF{t.Fatal("hash P06")}
 old[0]^=1
 defer func(){if recover()==nil{t.Error("corrupt fixture accepted")}}()
 buildRoles20(old)
}
