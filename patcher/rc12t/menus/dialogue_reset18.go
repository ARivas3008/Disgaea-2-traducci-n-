package menus

import (
 "encoding/binary"
 "encoding/json"
 "fmt"
 "os"
)

// ApplyDialogueReset18 chains P03 and P04 on the exact P02 staging ISO.
// This is experimental: clearing stale strings is not proof that the
// persistent hospital phrase is gone in the user's exact combat scene.
func ApplyDialogueReset18(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13D-P04: %v",v)}}()
 if update==nil{update=func(string,int){}}
 f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h=="fd156cd405fbf2faf26f1bc556c5640868e985a57d5ce73bc7dcf582a964989a","ISO P02 exacta")
 const elfOff int64=859052032
 old:=readAt(f,elfOff,3713152)
 must(sum(old)=="effa889f894d6b098cae80d8b74f8e3a1ff597aac387fc028dbe860101c930d2","EBOOT P02")
 b:=append([]byte(nil),old...)
 u:=func(o int)uint32{return binary.LittleEndian.Uint32(b[o:])}
 put:=func(o int,w uint32){binary.LittleEndian.PutUint32(b[o:],w)}
 j:=func(a uint32)uint32{return 0x08000000|((a>>2)&0x03ffffff)}
 seg:=int(u(28))+64
 must(u(seg)==1&&u(seg+4)==0x18a4d0&&u(seg+8)==0x08d41000&&u(seg+16)==0x36c8&&u(seg+20)==0x36c8,"Segmento P02")
 fo,va,sz:=int(u(seg+4)),u(seg+8),int(u(seg+16))
 sites:=[][3]uint32{{0x0888f204,21,0xa6a03864},{0x08890f5c,18,0xa6403864},{0x08891234,18,0xa6403864},{0x08891320,18,0xa6403864},{0x088914b8,18,0xa6403864},{0x0889172c,18,0xa6403864},{0x0889176c,18,0xa6403864},{0x0889108c,18,0x3c020001},{0x0889143c,18,0x3c020001},{0x088923bc,18,0xa6403864}}
 for i,s:=range sites{
  addr,reg,word:=s[0],s[1],s[2]
  off:=int(addr-0x08804000)+0x54
  must(u(off)==word,"Preimagen de transición")
  start:=fo+sz
  must(start+24<0x18f000,"Espacio reservado del banco")
  for _,x:=range b[start:start+24]{must(x==0,"Extensión no vacía")}
  put(off,j(va+uint32(sz)))
  words:=[]uint32{word,40<<26|reg<<21|0x3874,40<<26|reg<<21|0x38e4,40<<26|reg<<21|0x3954,j(addr+8),0}
  for n,w:=range words{put(start+n*4,w)}
  sz+=24
  put(seg+16,uint32(sz));put(seg+20,uint32(sz))
  if i==6{must(sum(b)=="44badc31e0b913bb7d48cdb485c15097b7230ce3f112909fa79e2762d28ed3d7","EBOOT P03")}
 }
 must(sum(b)=="8729716a85439689ab01b70da0b79d08755f4483a29bd34a6998cfb519c547c4","EBOOT P04")
 update("Limpiando estado de diez transiciones de diálogo...",95)
 writeAt(f,elfOff,b);must(f.Sync()==nil,"Sincronización P04")
 h,e=hashFile(f);must(e==nil&&h=="8264d84361f6f0efe44e690c7fa2ebb229b5aedde9ff2da368f87f2c3d2313df","ISO P04 final")
 q:=map[string]any{"version":"RC13D-P04 experimental","output_sha256":h,"reset_sites":10,"runtime_certified":false,"release_allowed":false}
 z,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e}
 return os.WriteFile(reportPath,z,0600)
}
