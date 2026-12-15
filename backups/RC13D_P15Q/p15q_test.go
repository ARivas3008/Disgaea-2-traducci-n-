package main
import("os";"testing";"bytes";"encoding/binary")
func TestP15QResource(t *testing.T){
 path:=os.Getenv("D2_P15P_ISO");if path==""{t.Skip("exact P15P ISO required")}
 f,e:=os.Open(path);if e!=nil{t.Fatal(e)};defer f.Close()
 var p OverlayManifest;parse("overlay_manifest.json",&p)
 if hashFile(f)!=p.P15PSHA{t.Fatal("P15P SHA")}
 r:=p.P15Q[0];a:=readAt(f,r.Offset,r.SourceSize);verify(load(r.Delta),r.DeltaSHA,r.Delta)
 b:=deltaBytes(a,r.Patch);if sum(b)!=r.TargetSHA{t.Fatal("ELF output")}
 want:=append([]byte(nil),a...)
 for _,v:=range []struct{va int; data string}{{0x08917c50,"80ffbd27"},{0x08917f1c,"cd08023c171f428016004014080904245ea7220e950c042423004014680304245ea7220e530d0424010003241e004310650304245ea7220e560d04240100032419004310660304245ea7220e570d042401000324140043106b03042412000010670304245ea7220e00000000690304246a0303240b2062005648240e00000000212840006c00a0af2000a427c144200e6c00a627cb08043c4c85240e10368424070000106000a2af5648240e00000000212840009c45200e2000a4276000a0afa048240e2000a4276400a2af6000a38f21384300ab01e82c0700001517000824fdff42246400a2af2a4843000b10690021384000280008246800a8af1000e724e001022423104700438002002120000218000524f8be0634d39c220e080009246800a88f1700032408000426050003111d0005246400a28fe00103242310620043200200a785240e2000a8276000a28f0f0040106800a38f17000824060068142e0005246400a38f0800042621208300040000101d000524e00103242310620043200200cb08083ca785240e10360825000000000000000000000000000000000000000000000000"},{0x08918234,"8000bd27"},{0x0892169c,"803f023c006082449708073ca7c70634a43fe724466300460800092438a1220a21500000"}}{
  copy(want[v.va-0x08803fac:],hx(v.data))
 }
 if !bytes.Equal(want,b){t.Fatal("unexpected ELF change")}
 if binary.LittleEndian.Uint32(b[0x08917c50-0x08803fac:])!=0x27bdff80||binary.LittleEndian.Uint32(b[0x08918234-0x08803fac:])!=0x27bd0080{t.Fatal("stack")}
 if !bytes.Equal(a[0x18f000:],b[0x18f000:]){t.Fatal("bank")}
}
func TestRejectP15QCorrupt(t *testing.T){
 var p OverlayManifest;parse("overlay_manifest.json",&p);r:=p.P15Q[0]
 defer func(){if recover()==nil{t.Fatal("corrupt P15Q accepted")}}()
 deltaBytes(make([]byte,r.SourceSize),r.Patch)
}
