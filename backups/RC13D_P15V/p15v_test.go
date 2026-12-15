package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15VResource(t *testing.T){
 path:=os.Getenv("D2_P15U_ISO");if path==""{t.Skip("exact P15U ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15USHA{t.Fatal("P15U SHA")}
 r:=p.P15V[0];a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
 b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal("ELF output")}
 if !bytes.Equal(a[0x18f000:],b[0x18f000:]){t.Fatal("banks")}
 old:=map[int]int{};id:=283
 for i:=0;i<215;i++{o:=0x088f187c-0x08803fac+2*i;id+=int(a[o]);old[id]=100+int(a[o+1])}
 id=0;cur:=map[int]int{}
 for i:=0;i<220;i++{o:=0x088f1874-0x08803fac+2*i;id+=int(b[o]);cur[id]=100+int(b[o+1])}
 for id,w:=range old{if cur[id]!=w{t.Fatal("old width changed",id)}}
 for id,w:=range map[int]int{6:147,7:150,27:138,28:169,31:169}{if cur[id]!=w{t.Fatal("new name width",id)}}
 for _,v:=range [][2]uint32{{0x089215b8,0x35291874},{0x089215bc,0x240a00dc},{0x089215c0,0x240c0000},{0x08926934,0x0e24854c},{0x08926948,0x0e24854c},{0x0892693c,0x28410049},{0x08926944,0x24020048}}{
 if binary.LittleEndian.Uint32(b[v[0]-0x08803fac:])!=v[1]{t.Fatal("instruction",v[0])}}
 for i:=range a{if a[i]!=b[i]&&!((i>=972960&&i<973440)||(i>=1168908&&i<1168918)||(i>=1190280&&i<1190302)){t.Fatal("unexpected byte",i)}}
}
func TestRejectP15VCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15V[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15V accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
