package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15RResource(t *testing.T){
 path:=os.Getenv("D2_P15Q_ISO");if path==""{t.Skip("exact P15Q ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15QSHA{t.Fatal("P15Q SHA")}
 r:=p.P15R[0];a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
 b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal("ELF output")}
 want:=append([]byte(nil),a...)
 for _,v:=range [][3]uint32{{0x88bd76c,0x24040050,0x24040051},{0x88bd778,0xe2448e8,0xe2448a0},{0x88bdf18,0xe2448e8,0xe2448a0},{0x8926728,0xe2448e8,0xe2448a0},{0x8954180,0xe2448e8,0xe2448a0}}{
  pos:=v[0]-0x08803fac
  if binary.LittleEndian.Uint32(a[pos:])!=v[1]{t.Fatal("preimage",v[0])}
  binary.LittleEndian.PutUint32(want[pos:],v[2])
 }
 if !bytes.Equal(want,b){t.Fatal("unexpected change")}
}
func TestRejectP15RCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15R[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15R accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
