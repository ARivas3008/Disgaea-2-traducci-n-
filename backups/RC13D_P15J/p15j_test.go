package main
import("testing";"os";"bytes";"encoding/binary")
func TestP15JResource(t *testing.T){
 path:=os.Getenv("D2_P15I_ISO");if path==""{t.Skip("exact P15I ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15ISHA{t.Fatal("P15I SHA")}
 r:=p.P15J[0];a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
 b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal("ELF output")}
 if !bytes.Equal(a[0x18f000:],b[0x18f000:]){t.Fatal("banks")}
 for _,va:=range []int{0x8918058,0x8920c14,0x89216ec}{
  if binary.LittleEndian.Uint32(b[va-0x08803fac:])!=0xe2448a0{t.Fatal("JAL")}
 }
}
func TestRejectP15JCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15J[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15J accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
