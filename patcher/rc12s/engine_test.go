package main
import("bytes";"os";"testing")
func TestOriginalResources(t *testing.T){
 p:=os.Getenv("D2_FIXTURE");if p==""{t.Skip("local original prefix required")}
 f,e:=os.Open(p);if e!=nil{t.Fatal(e)};defer f.Close()
 s:=startRead(f);raw:=decode(s)
 if sum(s)!="16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18"{t.Fatal("source START")}
 if !bytes.Equal(compress(raw,s),s){t.Fatal("native compression differs")}
 x:=labels();db:=patchMenus(get(raw,"InProgramTxtDB.dat"),x)
 ni,no:=patchNPC(get(raw,"char.dat"),readAt(f,charOff,102176),x)
 z:=compress(rebuild(raw,map[string][]byte{"char.dat":ni}),s)
 if sum(z)!="1a0e7257bf41fd38f89be627eb9684c591db567b77e27f2f7719c069291337c2"{t.Fatal("RC12R diagnostic mismatch")}
 if len(z)!=5012985||len(z)<=capStart{t.Fatal("overflow guard")}
 _=no
 zz:=compress(rebuild(raw,map[string][]byte{"char.dat":ni,"InProgramTxtDB.dat":db}),s)
 t.Logf("combined original-resource diagnostic only: bytes=%d SHA=%s",len(zz),sum(zz))
}
func TestRoundtrip(t *testing.T){raw:=bytes.Repeat([]byte("Hola\x01 hola\x00"),1000);h:=make([]byte,16);copy(h,[]byte("dat\x00"));h[12]=1;z:=compress(raw,h);if !bytes.Equal(decode(z),raw){t.Fatal("roundtrip")}}
func TestRejectInput(t *testing.T){d:=t.TempDir();p:=d+"/bad.iso";if e:=os.WriteFile(p,[]byte("bad"),0600);e!=nil{t.Fatal(e)};if _,e:=runPatch(p,"",d,nil);e==nil{t.Fatal("bad accepted")};ls,_:=os.ReadDir(d);if len(ls)!=1{t.Fatal("output leaked")}}
