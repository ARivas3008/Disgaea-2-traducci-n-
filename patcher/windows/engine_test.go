package main
import("crypto/sha256";"encoding/hex";"io";"os";"path/filepath";"fmt";"testing")
func digest(t *testing.T,p string)string{t.Helper();f,e:=os.Open(p);if e!=nil{t.Fatal(e)};defer f.Close();h:=sha256.New();if _,e=io.Copy(h,f);e!=nil{t.Fatal(e)};return hex.EncodeToString(h.Sum(nil))}
func TestLocalPayloads(t *testing.T){
 r:=os.Getenv("D2_TEST_ROOT");if r==""{t.Skip("local inputs only")}
 m,e:=readManifest();if e!=nil{t.Fatal(e)}
 // The incomplete fixture must be REJECTED by the real full-image hash gate.
 original:=filepath.Join(r,"original.iso")
 if f,e:=checkFile(original,m.Base.SourceSHA,m.Base.SourceSize);e==nil{f.Close();t.Fatal("incomplete fixture passed authentic ISO gate")}
 // Verify the delta algorithm against the resource-verified diagnostic fixture.
 // The shipped manifest remains unchanged. Only this test uses fixture digests.
 p:=*m.Base;p.SourceSHA=digest(t,original);p.TargetSHA=digest(t,filepath.Join(r,"build","RC11O.iso"))
 f,e:=checkFile(original,p.SourceSHA,p.SourceSize);if e!=nil{t.Fatal(e)};defer f.Close()
 d:=t.TempDir();dest:=filepath.Join(d,"fixture-output.iso")
 if e=applyDelta(f,dest,p,nil);e!=nil{t.Fatal(e)}
 if digest(t,dest)!=p.TargetSHA{t.Fatal("fixture delta readback")};os.Remove(dest)
 // The true original DLCs are complete: verify all eighteen final outputs.
 count:=0
 for _,v:=range m.DLC{for i:=v.First;i<v.Last;i++{
  n:=fmt.Sprintf("DL_JP_%02d.EDAT",i);sf,e:=checkFile(filepath.Join(r,"dlc",n),v.SourceSHA,v.SourceSize);if e!=nil{t.Fatal(e)}
  dst:=filepath.Join(d,n);if e=applyDelta(sf,dst,v,nil);e!=nil{sf.Close();t.Fatal(e)};sf.Close()
  if digest(t,dst)!=digest(t,filepath.Join(r,"dlc_merged",n)){t.Fatal(n,"mismatch")}
  os.Remove(dst);count++
 }}
 if count!=18{t.Fatal(count)}
 // Wrong output hash must remove generated file.
 v:=m.DLC[0];sf,e:=checkFile(filepath.Join(r,"dlc","DL_JP_00.EDAT"),v.SourceSHA,v.SourceSize);if e!=nil{t.Fatal(e)};defer sf.Close();v.TargetSHA="0000000000000000000000000000000000000000000000000000000000000000";bad:=filepath.Join(d,"bad.edat")
 if e=applyDelta(sf,bad,v,nil);e==nil{t.Fatal("wrong output digest accepted")}
 if _,e=os.Stat(bad);!os.IsNotExist(e){t.Fatal("invalid output preserved")}
 t.Log("base fixture delta exact; authentic ISO gate rejects fixture; 18 DLC deltas exact; corrupt target rejected and removed")
}
