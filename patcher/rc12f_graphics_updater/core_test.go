package main
import("os";"testing";"io")
func TestNativeRanges(t *testing.T){
 m,e:=inventory();if e!=nil{t.Fatal(e)}
 f,e:=os.CreateTemp("","d2fixture");if e!=nil{t.Fatal(e)};defer os.Remove(f.Name());defer f.Close()
 if e=f.Truncate(expectedSize);e!=nil{t.Fatal(e)}
 src,e:=os.Open("../prefix_slice.bin");if e!=nil{t.Fatal(e)};defer src.Close()
 for _,r:=range m.Records{b:=make([]byte,r.Size);if _,e=src.ReadAt(b,r.Offset-519602176);e!=nil{t.Fatal(e)};if _,e=f.WriteAt(b,r.Offset);e!=nil{t.Fatal(e)}}
 // conflict must be rejected before modifying the first range.
 last:=m.Records[len(m.Records)-1];b:=make([]byte,last.Size);f.ReadAt(b,last.Offset);v:=b[0]^1;f.WriteAt([]byte{v},last.Offset)
 if e=apply(f,m);e==nil{t.Fatal("conflict accepted")}
 first:=m.Records[0];a:=make([]byte,first.Size);f.ReadAt(a,first.Offset);if digest(a)!=first.Old{t.Fatal("partial write")}
 f.WriteAt(b,last.Offset)
 // guard bytes just outside the intervals.
 for _,r:=range m.Records{if _,e=f.WriteAt([]byte{0xAA},r.Offset-1);e!=nil{t.Fatal(e)}}
 if e=apply(f,m);e!=nil{t.Fatal(e)}
 if e=apply(f,m);e!=nil{t.Fatal(e)}
 for _,r:=range m.Records{a:=make([]byte,r.Size);_,e=f.ReadAt(a,r.Offset);if e!=nil||digest(a)!=r.New{t.Fatal(r.Name,e)};var g [1]byte;f.ReadAt(g[:],r.Offset-1);if g[0]!=0xAA{t.Fatal("outside changed")}}
 _=io.EOF
}
