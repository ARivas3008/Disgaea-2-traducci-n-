package menus

import (
 "bytes"
 "encoding/binary"
 "fmt"
 "hash/fnv"
 "testing"
)
func TestReview26(t *testing.T){
 vals:=make([][]byte,1105)
 for i:=range vals{vals[i]=[]byte("original")}
 for _,x:=range review26Labels{vals[x.ID]=review26Encode(x.Before)}
 db:=make([]byte,8)
 for _,v:=range vals{db=append(db,v...);db=append(db,0,0)}
 db=append(db,make([]byte,(-len(db))&15)...)
 z:=review26DB(db,nil)
 var got [][]byte
 for _,v:=range bytes.Split(z[8:],[]byte{0}){if len(v)>0{got=append(got,v)}}
 for _,x:=range review26Labels{vals[x.ID]=review26Encode(x.After)}
 for i,v:=range vals{if !bytes.Equal(v,got[i]){t.Fatal("ID",i)}}
 for _,outer:=range []bool{false,true}{
  stride,count:=246,500;if outer{stride,count=258,396}
  b:=make([]byte,8+stride*count);copy(b[8+286*stride:],[]byte("Sean"));copy(b[8+286*stride+23:],[]byte("Cartero"))
  if !outer{copy(b[8+303*stride:],[]byte("Tempei"));copy(b[8+303*stride+23:],review26Encode("Vendedor de música"))}
  want:=append([]byte(nil),b...);copy(want[8+286*stride+23:],[]byte("Cartera"))
  if !outer{clear(want[8+303*stride+23:8+303*stride+46]);copy(want[8+303*stride+23:],[]byte("Vendedora musical"))}
  if !bytes.Equal(review26Char(b,nil,outer),want){t.Fatal("CHAR",outer)}
 }
 music:=make([]byte,0x80);copy(music[0x18:],review26Encode("Reproducción aleatoria"));copy(music[0x30:],[]byte("description"))
 want:=append([]byte(nil),music...);clear(want[0x18:0x30]);copy(want[0x18:],[]byte("Al azar"))
 if !bytes.Equal(review26Music(music,nil),want){t.Fatal("music")}
 elf:=make([]byte,0x18f000+112);row:=elf[0x18f000:0x18f000+108];copy(row,review26Encode("Reproducción aleatoria"))
 h:=fnv.New32a();h.Write(row);binary.LittleEndian.PutUint32(elf[0x18f000+108:],h.Sum32())
 clear(music[0x18:0x30]);copy(music[0x18:],[]byte("~@0000@~"))
 if !bytes.Equal(review26Music(music,elf),want){t.Fatal("bank")}
 for _,c:=range []struct{name string; f func()}{
  {"checksum",func(){elf[0x18f000+108]^=1;review26Music(music,elf)}},
  {"preimage",func(){review26Music(want,nil)}},
  {"invalid reference",func(){review26Resolve([]byte("~@9999@~"),elf)}},
 }{t.Run(c.name,func(t *testing.T){defer func(){if recover()==nil{t.Fatal(fmt.Sprintf("No reject %s",c.name))}}();c.f()})}
}
