package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15KResources(t *testing.T){
 path:=os.Getenv("D2_P15J_ISO");if path==""{t.Skip("exact P15J ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15JSHA{t.Fatal("P15J SHA")}
 for _,r:=range p.P15K{
  a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
  b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal(r.Name)}
  if r.SizeOff!=0{
   x,y:=decode(a),decode(b)
   changed:=0;for _,v:=range members(x){if !bytes.Equal(v.data,get(y,v.name)){if v.name!="InProgramTxtDB.dat"&&v.name!="music.dat"{t.Fatal(v.name)};changed++}}
   if changed!=2{t.Fatal("START member count")}
   old,new:=[][]byte{},[][]byte{}
   for _,v:=range bytes.Split(get(x,"InProgramTxtDB.dat")[8:],[]byte{0}){if len(v)>0{old=append(old,v)}}
   for _,v:=range bytes.Split(get(y,"InProgramTxtDB.dat")[8:],[]byte{0}){if len(v)>0{new=append(new,v)}}
   if len(new)!=1105||len(old)!=len(new){t.Fatal("DB count")}
   for i,v:=range old{if i!=933&&i!=941&&!bytes.Equal(v,new[i]){t.Fatal("unexpected DB row",i)}}
   if string(new[941])!="BGM del Mundo de los Objetos"{t.Fatal("BGM")}
   if !bytes.Equal(new[933],hx("457363756368612074656d617320636f6d707261646f73206f20616a75737461206c61206df044736963612064656c204d756e646f206465206c6f73204f626a65746f732e")){t.Fatal("tooltip")}
   om,nm:=get(x,"music.dat"),get(y,"music.dat")
   if len(nm)!=8960||!bytes.Equal(om[:24],nm[:24])||!bytes.Equal(om[48:],nm[48:])||!bytes.Equal(nm[24:48],append(hx("526570726f6475636369f0436e20616c6561746f726961"),0)){t.Fatal("music field")}
  }else{
   if !bytes.Equal(a[0x18f000:],b[0x18f000:]){t.Fatal("banks")}
   for _,v:=range [][2]uint32{{0x8921788,0x240700a6},{0x892184c,0x240600a6},{0x8921850,0x240400be},{0x892185c,0x2407010f},{0x8921860,0x24080037},{0x8921a5c,0x24050075},{0x8921a68,0x24080037},{0x8921c44,0x2c410041},{0x8921cc0,0x0e2448a0}}{
    if binary.LittleEndian.Uint32(b[v[0]-0x08803fac:])!=v[1]{t.Fatalf("MIPS %x",v[0])}
   }
  }
 }
}
func TestRejectP15KCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15K[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15K accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
