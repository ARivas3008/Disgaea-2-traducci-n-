package main
import("os";"testing")
func TestP15HResourcePreimages(t *testing.T){
 path:=os.Getenv("D2_P15G_ISO");if path==""{t.Skip("exact P15G ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15GSHA{t.Fatal("P15G SHA")}
 for _,r:=range p.P15H{
  a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
  z:=deltaBytes(a,r.Patch);if sum(z)!=r.TargetSHA{t.Fatal(r.Name)}
  t.Log(r.Name,r.TargetSHA)
 }
}
func TestRejectP15HCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15H[1]
 defer func(){if recover()==nil{t.Fatal("corrupt input accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
