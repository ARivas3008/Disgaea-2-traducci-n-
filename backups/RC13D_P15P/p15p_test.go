package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15PResource(t *testing.T){
 path:=os.Getenv("D2_P15O_ISO");if path==""{t.Skip("exact P15O ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15OSHA{t.Fatal("P15O SHA")}
 r:=p.P15P[0];a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
 b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal("ELF output")}
 want:=append([]byte(nil),a...)
 for _,v:=range [][3]uint32{{0x0890a468,0x0e2448e8,0x0e24857c},{0x0890a558,0x0e2448e8,0x0e24857c},{0x0890a630,0x0e2448e8,0x0e24857c},{0x0890a718,0x0e2448e8,0x0e24857c},{0x0893af5c,0x0e2448e8,0x0e24857c},{0x0890a474,0x2447ffc3,0x24470008},{0x08928458,0x0e2448e8,0x0e2448a0},{0x08946aec,0x0e2448e8,0x0e2448a0},{0x089589bc,0x0e2448e8,0x0e2448a0},{0x089589d0,0x0e2448e8,0x0e2448a0}}{
  pos:=v[0]-0x08803fac
  if binary.LittleEndian.Uint32(a[pos:])!=v[1]{t.Fatal("preimage",v[0])}
  binary.LittleEndian.PutUint32(want[pos:],v[2])
 }
 pos:=0x089215f0-0x08803fac
 copy(want[pos:],hx("f0ffbd270c00bfaf0800a4afa048240e000000000800a88f00000991200020110100082580002a2dfbff40150000000000000a910100082582000b240b002b1500000000b1ff4b250a006b2df2ff601100000000feff422450000b24eeff4b1500000000ecff0010fdff422481000b24e9ff2b150000000040000b2406004b110000000093000b24e3ff4b1500000000e1ff0010ffff4224dfff0010f3ff42240c00bf8f0800e0031000bd27"))
 if !bytes.Equal(want,b){t.Fatal("unexpected changes")}
}
func TestRejectP15PCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15P[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15P accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
