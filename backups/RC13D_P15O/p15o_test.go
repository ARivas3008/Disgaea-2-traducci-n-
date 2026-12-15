package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15OResource(t *testing.T){
 path:=os.Getenv("D2_P15N_ISO");if path==""{t.Skip("exact P15N ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15NSHA{t.Fatal("P15N SHA")}
 r:=p.P15O[0];a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
 b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal("ELF output")}
 want:=append([]byte(nil),a...)
 for _,v:=range [][3]uint32{{0x088be4a8,0x0e2448e8,0x0e2448a0},{0x089294cc,0x0e2448e8,0x0e2448a0},{0x089295e4,0x0e2448e8,0x0e2448a0},{0x08929930,0x0e2448e8,0x0e2448a0},{0x08929a80,0x0e2448e8,0x0e2448a0},{0x08929cb4,0x0e2448e8,0x0e2448a0},{0x08953c8c,0x0e2448e8,0x0e2448a0},{0x08953c80,0x24040199,0x2404019a},{0x08955988,0x0e2448e8,0x0e2448a0}}{
  pos:=v[0]-0x08803fac
  if binary.LittleEndian.Uint32(a[pos:])!=v[1]{t.Fatal("preimage",v[0])}
  binary.LittleEndian.PutUint32(want[pos:],v[2])
 }
 if !bytes.Equal(want,b){t.Fatal("unexpected changes")}
}
func TestRejectP15OCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15O[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15O accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
