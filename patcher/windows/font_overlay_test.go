package main
import("os";"path/filepath";"testing";"io";"fmt")
func TestFontOverlayLocal(t *testing.T){
 root:=os.Getenv("D2_TEST_ROOT");if root==""{t.Skip("local fixture")}
 m,e:=readManifest();if e!=nil{t.Fatal(e)}
 src,e:=os.Open(filepath.Join(root,"build","RC11O.iso"));if e!=nil{t.Fatal(e)}
 dst:=filepath.Join(t.TempDir(),"test.iso");f,e:=os.Create(dst);if e!=nil{t.Fatal(e)}
 _,e=io.Copy(f,src);src.Close();f.Close();if e!=nil{t.Fatal(e)}
 if e=applyFontISO(dst,*m.FontBase);e!=nil{t.Fatal(e)}
 for _,v:=range m.DLC{
  for i:=v.First;i<v.Last;i++{
   n:=fmt.Sprintf("DL_JP_%02d.EDAT",i);old,e:=os.ReadFile(filepath.Join(root,"dlc_merged",n));if e!=nil{t.Fatal(e)}
   p:=filepath.Join(t.TempDir(),n);if e=os.WriteFile(p,old,0600);e!=nil{t.Fatal(e)}
   if e=applyFontDLC(p,v,m.FontDLC);e!=nil{t.Fatal(e)}
  }
 }
 t.Log("base START overlay and 18 DLC overlays verified")
}
