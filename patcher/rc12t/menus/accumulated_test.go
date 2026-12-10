package menus
import("bytes";"os";"path/filepath";"testing")
func TestRecoveredResources(t *testing.T){
 d:=os.Getenv("D2_RECOVERED_RESOURCES");if d==""{t.Skip("local exact recovered resources required")}
 s,e:=os.ReadFile(filepath.Join(d,"rc12p_start"));if e!=nil{t.Fatal(e)}
 if sum(s)!=pStart{t.Fatal("RC12P START")}
 outer,e:=os.ReadFile(filepath.Join(d,"char.dat"));if e!=nil{t.Fatal(e)}
 raw:=decode(s);x:=labels()
 q:=compress(rebuild(raw,map[string][]byte{"InProgramTxtDB.dat":patchMenus(get(raw,"InProgramTxtDB.dat"),x)}),s)
 if sum(q)!=qStart{t.Fatalf("RC12Q-B START mismatch: %s bytes %d",sum(q),len(q))}
 qr:=decode(q);ni,no:=patchNPC(get(qr,"char.dat"),outer,x)
 newRaw:=rebuild(qr,map[string][]byte{"char.dat":ni})
 newStart:=compress(newRaw,q)
 if len(newStart)>capStart{t.Fatal("capacity")}
 if !bytes.Equal(get(newRaw,"InProgramTxtDB.dat"),get(qr,"InProgramTxtDB.dat")){t.Fatal("menu changed")}
 for _,v:=range members(qr){if v.name!="char.dat"&&!bytes.Equal(v.data,get(newRaw,v.name)){t.Fatal("unexpected changed member",v.name)}}
 if !bytes.Equal(decode(newStart),newRaw){t.Fatal("roundtrip")}
 t.Logf("RC12Q-B exact START=%s bytes=%d; RC12T START=%s bytes=%d margin=%d; CHAR=%s",sum(q),len(q),sum(newStart),len(newStart),capStart-len(newStart),sum(no))
 if e=os.WriteFile(filepath.Join(d,"rc12t_start"),newStart,0600);e!=nil{t.Fatal(e)}
}
