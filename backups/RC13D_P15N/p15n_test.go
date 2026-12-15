package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15NResources(t *testing.T){
 path:=os.Getenv("D2_P15M_ISO");if path==""{t.Skip("exact P15M ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15MSHA{t.Fatal("P15M SHA")}
 for _,r:=range p.P15N{
  a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
  b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal(r.Name)}
  if r.SizeOff!=0{
   x,y:=decode(a),decode(b)
   for _,v:=range members(x){if v.name!="InProgramTxtDB.dat"&&!bytes.Equal(v.data,get(y,v.name)){t.Fatal(v.name)}}
   rows:=func(b []byte)[][]byte{out:=[][]byte{};for _,v:=range bytes.Split(b[8:],[]byte{0}){if len(v)>0{out=append(out,v)}};return out}
   aa,bb:=rows(get(x,"InProgramTxtDB.dat")),rows(get(y,"InProgramTxtDB.dat"))
   if len(aa)!=1105||len(bb)!=1105{t.Fatal("DB inventory")}
   edits:=map[int]string{40:"20f054456e20747520706f64657221",226:"20f054456e20747520706f64657221",68:"206861206c6c656761646f2e20f0544e6f207469656e657320736974696f21"}
   for i,v:=range aa{if h,ok:=edits[i];ok{if !bytes.Equal(bb[i],hx(h))||len(bb[i])>31{t.Fatal("DB",i)}}else if !bytes.Equal(v,bb[i]){t.Fatal("unexpected DB",i)}}
  }else{
   if !bytes.Equal(a[0x18f000:],b[0x18f000:]){t.Fatal("banks")}
   for _,v:=range [][2]uint32{{0x089215b4,0x3c09088f},{0x089215b8,0x3529187c},{0x089215bc,0x240a00d7},{0x088f17fc,0x0e23c68b},{0x088f1800,0x00000000},{0x088f1804,0x00408821},{0x088f1808,0x0a23c607},{0x088f180c,0x00000000},{0x088f1810,0x00000000},{0x088f1814,0x00000000},{0x088f1818,0x00000000},{0x088f1424,0x0e24854c},{0x088f1434,0x0e2448a0},{0x088f143c,0x26e40011},{0x088f1470,0x26e30011}}{if binary.LittleEndian.Uint32(b[v[0]-0x08803fac:])!=v[1]{t.Fatal("instruction",v[0])}}
  }
 }
}
func TestRejectP15NCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15N[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15N accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
