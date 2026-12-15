package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15TResources(t *testing.T){
 path:=os.Getenv("D2_P15S_ISO");if path==""{t.Skip("exact P15S ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15SSHA{t.Fatal("P15S SHA")}
 for _,r:=range p.P15T{
 a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
 b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal(r.Name)}
 if r.SizeOff!=0{
 x,y:=decode(a),decode(b)
 for _,v:=range members(x){if v.name!="InProgramTxtDB.dat"&&!bytes.Equal(v.data,get(y,v.name)){t.Fatal(v.name)}}
 old,new:=get(x,"InProgramTxtDB.dat"),get(y,"InProgramTxtDB.dat")
 rows:=func(d []byte)[][]byte{out:=[][]byte{};for _,v:=range bytes.Split(d[8:],[]byte{0,0}){if len(v)>0{out=append(out,v)}};return out}
 aa,bb:=rows(old),rows(new)
 if len(aa)!=1105||len(bb)!=1105||!bytes.Equal(old[:8],new[:8]){t.Fatal("DB structure")}
 edits:=map[int]string{479:"4d6f646f2064656c20637572736f72",482:"416e696d616369f0436e20646520616c6961646f73",483:"416e696d616369f0436e20646520656e656d69676f73",486:"416e696d616369f0436e2064656c2073697374656d61",489:"56656c6f6369646164206465206d6f76696d69656e746f",493:"56656c6f63696461642064656c20746578746f",500:"566f63657320646520657363656e6173",502:"45666563746f7320646520736f6e69646f"}
 for i,v:=range aa{if h,ok:=edits[i];ok{if !bytes.Equal(bb[i],hx(h)){t.Fatal("DB",i)}}else if !bytes.Equal(v,bb[i]){t.Fatal("unintended DB",i)}}
 }else{
 want:=append([]byte(nil),a...)
 for _,v:=range [][3]uint32{{0x08952214,0x240700b4,0x240700d3},{0x0895288c,0x240700b4,0x240700d3},{0x08952890,0x24040119,0x240400fa},{0x08952efc,0x24040119,0x240400fa},{0x089528e8,0x240700a4,0x240700c3},{0x089528dc,0x24040121,0x24040102},{0x08952928,0x240700a4,0x240700c3},{0x0895291c,0x24040121,0x24040102},{0x08952970,0x240700b0,0x240700cf},{0x08952964,0x24040121,0x24040102},{0x089529b0,0x240700ab,0x240700ca},{0x089529a4,0x24040121,0x24040102},{0x089529f8,0x240700b0,0x240700cf},{0x089529ec,0x24040121,0x24040102},{0x08952a38,0x240700ab,0x240700ca},{0x08952a2c,0x24040121,0x24040102},{0x08952a80,0x240700cf,0x240700ee},{0x08952a74,0x24040121,0x24040102},{0x08952ac0,0x240700d0,0x240700ef},{0x08952ab4,0x24040121,0x24040102},{0x08952b08,0x240700cf,0x240700ee},{0x08952afc,0x24040121,0x24040102},{0x08952b50,0x240700d0,0x240700ef},{0x08952b44,0x24040121,0x24040102},{0x08952b90,0x240700d0,0x240700ef},{0x08952b84,0x24040121,0x24040102},{0x08952bd8,0x240700c5,0x240700e4},{0x08952bd0,0x24040121,0x24040102},{0x08952c20,0x240700cf,0x240700ee},{0x08952c18,0x24040121,0x24040102},{0x08952c68,0x240700d0,0x240700ef},{0x08952c60,0x24040121,0x24040102},{0x08952ca8,0x240700d0,0x240700ef},{0x08952ca0,0x24040121,0x24040102},{0x08952cdc,0x24040121,0x24040102},{0x08952d68,0x24040121,0x24040102},{0x08952df4,0x24040121,0x24040102},{0x08952e80,0x24040121,0x24040102}}{pos:=v[0]-0x08803fac;if binary.LittleEndian.Uint32(a[pos:])!=v[1]{t.Fatal("preimage",v[0])};binary.LittleEndian.PutUint32(want[pos:],v[2])}
 if !bytes.Equal(want,b){t.Fatal("unintended ELF change")}
 }
 }
}
func TestRejectP15TCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15T[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15T accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
