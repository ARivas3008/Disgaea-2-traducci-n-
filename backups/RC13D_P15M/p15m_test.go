package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15MResource(t *testing.T){
 path:=os.Getenv("D2_P15L_ISO");if path==""{t.Skip("exact P15L ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15LSHA{t.Fatal("P15L SHA")}
 r:=p.P15M[0];a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
 b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal("ELF output")}
 if !bytes.Equal(a[0x1620c0:],b[0x1620c0:]){t.Fatal("data or banks")}
 edits:=[][3]uint32{{0x088b3360,0x0e2448e8,0x0e2448a0},{0x088c9458,0x0e2448e8,0x0e2448a0},{0x0891f4e0,0x0e2448e8,0x0e2448a0},{0x0891f8f4,0x0e2448e8,0x0e2448a0},{0x0891fab8,0x0e2448e8,0x0e2448a0},{0x089264d4,0x0e2448e8,0x0e2448a0},{0x0892fae0,0x0e2448e8,0x0e2448a0},{0x089327a8,0x0e2448e8,0x0e2448a0},{0x0893afe4,0x0e2448e8,0x0e2448a0},{0x0893b064,0x0e2448e8,0x0e2448a0},{0x089536ec,0x0e2448e8,0x0e2448a0},{0x0890c444,0x0e2448e8,0x0e2448a0},{0x0890e0e8,0x0e2448e8,0x0e2448a0},{0x0890e7e4,0x0e2448e8,0x0e2448a0},{0x0890ee2c,0x0e2448e8,0x0e2448a0},{0x0890e174,0x0e2448e8,0x0e2448a0},{0x0890e1e0,0x0e2448e8,0x0e2448a0},{0x08953680,0x0e2448e8,0x0e2448a0},{0x08953688,0x24470010,0x2447000e},{0x08954828,0x0e2448e8,0x0e2448a0},{0x08954830,0x24470010,0x2447000e},{0x088d05d0,0x0e2448e8,0x0e2448a0}}
 want:=append([]byte(nil),a...)
 for _,v:=range edits{
  pos:=v[0]-0x08803fac
  if binary.LittleEndian.Uint32(a[pos:])!=v[1]{t.Fatalf("preimage %08x",v[0])}
  binary.LittleEndian.PutUint32(want[pos:],v[2])
 }
 if !bytes.Equal(want,b){t.Fatal("unexpected changed bytes")}
}
func TestRejectP15MCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15M[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15M accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
