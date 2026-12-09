package main
import("bytes";"os";"testing")
func TestNamesManifest(t *testing.T){
 data,e:=bundle.ReadFile("assets/names_rc12p.json");if e!=nil{t.Fatal(e)}
 m,e:=parseNames(data);if e!=nil{t.Fatal(e)}
 if m.Rects[7].Label!="Papá"||m.Rects[7].UV[3]!=21||m.Rects[8].Label!="Axel"||m.Rects[8].UV[2]!=39{t.Fatal("RC12P revision missing")}
 bad:=append([]byte(nil),data...);bad[0]^=1
 if _,e=parseNames(bad);e==nil{t.Fatal("bad manifest accepted")}
}
func TestRC12P(t *testing.T){
 if os.Getenv("RC12P_QA_TXP")==""||os.Getenv("RC12P_QA_ELF")==""||os.Getenv("RC12P_QA_ISO")==""{t.Skip("authentic local resources required")}
 data,e:=bundle.ReadFile("assets/names_rc12p.json");if e!=nil{t.Fatal(e)}
 m,e:=parseNames(data);if e!=nil{t.Fatal(e)}
 old,e:=os.ReadFile(os.Getenv("RC12P_QA_TXP"));if e!=nil{t.Fatal(e)}
 elf,e:=os.ReadFile(os.Getenv("RC12P_QA_ELF"));if e!=nil{t.Fatal(e)}
 tx,e:=namesTexture(m,old);if e!=nil{t.Fatal(e)}
 pos,r,e:=namesRenderer(m,elf);if e!=nil{t.Fatal(e)}
 if e=namesValidate(m,tx,r);e!=nil{t.Fatal(e)}
 t.Log("22 IDs, all transparent margins, 88 screen bounds, exact texture and renderer")
 again,e:=namesTexture(m,tx);if e!=nil||!bytes.Equal(again,tx){t.Fatal("idempotence",e)}
 bad:=append([]byte(nil),old...);bad[0]^=1
 if _,e=namesTexture(m,bad);e==nil{t.Fatal("bad texture accepted")}
 p,e:=namesELFOffset(elf,m.Contexts[0].VA,m.Contexts[0].Size);if e!=nil{t.Fatal(e)}
 bad=append([]byte(nil),elf...);bad[p]^=1
 if _,_,e=namesRenderer(m,bad);e==nil{t.Fatal("bad context accepted")}
 bad=append([]byte(nil),elf...);bad[pos]^=1
 if _,_,e=namesRenderer(m,bad);e==nil{t.Fatal("bad renderer preimage accepted")}
 bad=append([]byte(nil),elf...);copy(bad[pos:],r)
 if _,rr,e:=namesRenderer(m,bad);e!=nil||!bytes.Equal(rr,r){t.Fatal("renderer idempotence",e)}
 mm:=m;mm.Rects=append([]namesRect(nil),m.Rects...);mm.Rects[0].UV[2]--
 if e=namesValidate(mm,tx,r);e==nil{t.Fatal("incorrect UV accepted")}
 // Mutate a transparent border and update the test-only target hash.
 bad=append([]byte(nil),tx...);x,y:=m.Rects[0].UV[0],m.Rects[0].UV[1]
 i:=80+y*128+x/2;if x%2==0{bad[i]|=15}else{bad[i]|=240}
 mm=m;mm.TargetSHA=namesHash(bad)
 if e=namesValidate(mm,bad,r);e==nil{t.Fatal("clipped margin accepted")}
 f,e:=os.Open(os.Getenv("RC12P_QA_ISO"));if e!=nil{t.Fatal(e)};defer f.Close()
 st,e:=f.Stat();if e!=nil{t.Fatal(e)}
 s,e:=namesTXP(f,st.Size());if e!=nil||s.Off!=520048640||s.Size!=32848{t.Fatal("name extent",s,e)}
 s,e=namesExtent(f,st.Size(),"PSP_GAME/SYSDIR/EBOOT.BIN");if e!=nil||s.Off!=65536||s.Size!=1611136{t.Fatal("ELF extent",s,e)}
 if e=applyNamesISO(os.Getenv("RC12P_QA_ISO"));e==nil{t.Fatal("incomplete image accepted")}
 t.Log("authentic source resource checks, conflict rejection, idempotence, dynamic lookup and truncated ISO rejection PASS")
}
