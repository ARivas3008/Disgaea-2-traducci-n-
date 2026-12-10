package main
import("os";"path/filepath";"fmt";"testing")
func TestRecoveredDLC(t *testing.T){
 d:=os.Getenv("D2_DLC_FIXTURE");if d==""{t.Skip("local original DLC required")}
 m,e:=readManifest();if e!=nil{t.Fatal(e)}
 if m.Base==nil||m.FontBase==nil||len(m.DLC)!=5||len(m.FontDLC)!=5{t.Fatal("manifest")}
 pb,e:=checkFile(filepath.Join(d,"PARAM.PBP"),m.PBPHash,-1);if e!=nil{t.Fatal(e)};pb.Close()
 out:=t.TempDir();count:=0
 for _,v:=range m.DLC{for i:=v.First;i<v.Last;i++{name:=fmt.Sprintf("DL_JP_%02d.EDAT",i);f,e:=checkFile(filepath.Join(d,name),v.SourceSHA,v.SourceSize);if e!=nil{t.Fatal(e)}
 target:=filepath.Join(out,name);e=applyDelta(f,target,v,nil);f.Close();if e!=nil{t.Fatal(e)}
 if e=applyFontDLC(target,v,m.FontDLC);e!=nil{t.Fatal(e)}
 count++}}
 if count!=18{t.Fatal("DLC count")};t.Log("18/18 DLC and PARAM.PBP exact; both delta stages validated")
}
func TestRejectBadOriginal(t *testing.T){
 d:=t.TempDir();p:=filepath.Join(d,"bad.iso");if e:=os.WriteFile(p,[]byte("bad"),0600);e!=nil{t.Fatal(e)}
 if _,e:=runPatch(p,"",d,nil);e==nil{t.Fatal("invalid original accepted")}
 ls,_:=os.ReadDir(d);if len(ls)!=1{t.Fatal("output leaked")}
}
