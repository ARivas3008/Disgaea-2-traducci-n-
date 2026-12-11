package menus
import("bytes";"fmt";"os";"path/filepath";"testing")
func TestCompact21(t *testing.T){
 d:=os.Getenv("D2_RESOURCE_DIR");if d==""{t.Skip("P06 private resources")}
 read:=func(n string)[]byte{b,e:=os.ReadFile(filepath.Join(d,n));if e!=nil{t.Fatal(e)};return b}
 s:=read("START_P06.lzs");a:=buildCompact21(s);if !bytes.Equal(a,read("START_P07.lzs")){t.Fatal("resource differs")}
 x,y:=members(decode(s)),members(decode(a))
 if len(x)!=len(y){t.Fatal("inventory")}
 for i,m:=range x{if m.name!=y[i].name||(m.name!="InProgramTxtDB.dat"&&!bytes.Equal(m.data,y[i].data)){t.Fatal("unrelated resource",m.name)}}
 b,c:=get(decode(s),"InProgramTxtDB.dat"),get(decode(a),"InProgramTxtDB.dat")
 split:=func(x []byte)[][]byte{v:=[][]byte{};for _,m:=range bytes.Split(x[8:],[]byte{0}){if len(m)>0{v=append(v,m)}};return v}
 bv,cv:=split(b),split(c);n:=0;for i:=range bv{if !bytes.Equal(bv[i],cv[i]){n++}}
 if n!=4||len(bv)!=1105||len(cv)!=1105{t.Fatal("changed labels",n)}
 for _,i:=range []int{0,5,9,13,17}{src:=read(fmt.Sprintf("DLC_%02d.edat",i));dst:=buildCompactDLC21(src,i);if len(dst)==0{t.Fatal("DLC output")}}
 defer func(){if recover()==nil{t.Error("corrupt START accepted")}}()
 s[0]^=1;buildCompact21(s)
}
