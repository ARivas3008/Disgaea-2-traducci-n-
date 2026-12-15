package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15IResources(t *testing.T){
 path:=os.Getenv("D2_P15H_ISO");if path==""{t.Skip("exact P15H ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15HSHA{t.Fatal("P15H SHA")}
 for _,r:=range p.P15I{
  a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
  b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal(r.Name)}
  if r.SizeOff!=0{
   x,y:=decode(a),decode(b)
   for _,v:=range members(x){if v.name!="InProgramTxtDB.dat"&&!bytes.Equal(v.data,get(y,v.name)){t.Fatal(v.name)}}
   items:=[][]byte{};for _,v:=range bytes.Split(get(y,"InProgramTxtDB.dat")[8:],[]byte{0}){if len(v)>0{items=append(items,v)}}
   if len(items)!=1105||!bytes.Equal(items[175],append([]byte{0x81,0xa0},[]byte("Mostrar alcance de movimiento")...)){t.Fatal("label")}
  }else{
   if !bytes.Equal(a[0x18f000:],b[0x18f000:]){t.Fatal("banks")}
   n:=0;for i:=range a{if a[i]!=b[i]{n++}};if n!=3{t.Fatal("unexpected ELF changed bytes",n)}
   for _,v:=range [][2]uint32{{0x088da72c,0x240200c2},{0x0890a474,0x2447ffc3}}{if binary.LittleEndian.Uint32(b[v[0]-0x08803fac:])!=v[1]{t.Fatal("MIPS")}}
  }
 }
}
func TestRejectP15ICorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15I[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15I input accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
