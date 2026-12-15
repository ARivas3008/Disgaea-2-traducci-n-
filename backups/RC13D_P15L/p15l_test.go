package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15LResource(t *testing.T){
 path:=os.Getenv("D2_P15K_ISO");if path==""{t.Skip("exact P15K ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15KSHA{t.Fatal("P15K SHA")}
 r:=p.P15L[0];a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
 b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal("ELF output")}
 if !bytes.Equal(a[0x18f000:],b[0x18f000:]){t.Fatal("banks")}
 if binary.LittleEndian.Uint32(b[776760:])!=0x0e24854c{t.Fatal("JAL")}
 for i:=range a{if a[i]!=b[i]&&!(i>=776760&&i<776764)&&!(i>=1168772&&i<1169172){t.Fatal("unexpected ELF change",i)}}
}
func TestRejectP15LCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15L[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15L accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
