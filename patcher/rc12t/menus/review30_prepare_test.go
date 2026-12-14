package menus

import ("bytes";"encoding/json";"encoding/hex";"testing")

func review30FixturePlan(a,b []byte) review30RangePlan {
 p:=review30RangePlan{Before:sum(a),After:sum(b)}
 for i:=0;i<len(a);{
  if a[i]==b[i]{i++;continue}
  j:=i+1;for j<len(a)&&a[j]!=b[j]{j++}
  row,_:=json.Marshal([]any{i,hex.EncodeToString(a[i:j]),hex.EncodeToString(b[i:j])})
  var r []json.RawMessage;json.Unmarshal(row,&r);p.Ranges=append(p.Ranges,r);i=j
 }
 return p
}
func TestReview30ELF(t *testing.T){
 a:=make([]byte,3713152);put(a[28:],0x18cb00)
 seg:=0x18cb40
 put(a[seg+4:],0x18a4d0);put(a[seg+8:],0x08d41000)
 put(a[seg+16:],19136);put(a[seg+20:],19136)
 sites:=[]int{1065356,1066008,1068692}
 for _,p:=range sites{put(a[p:],0x0e3512f7)}
 a[0x18f000]=123
 b:=append([]byte(nil),a...)
 put(b[seg+16:],19236);put(b[seg+20:],19236)
 for _,p:=range sites{put(b[p:],0x0e3516b0)}
 copy(b[0x18ef90:],[]byte("synthetic resident payload"))
 if !bytes.Equal(review30ELF(a,review30FixturePlan(a,b)),b){t.Fatal("ELF merger")}
 b[0x18f000]=124
 defer func(){if recover()==nil{t.Fatal("bank change accepted")}}()
 review30ELF(a,review30FixturePlan(a,b))
}
func TestReview30Members(t *testing.T){
 vals:=make([][]byte,1105)
 for i:=range vals{vals[i]=[]byte("original")}
 for _,x:=range review26Labels{vals[x.ID]=review26Encode(x.Before)}
 db:=make([]byte,8)
 for _,v:=range vals{db=append(db,v...);db=append(db,0,0)}
 db=append(db,make([]byte,(-len(db))&15)...)
 ch:=make([]byte,8+246*500)
 copy(ch[8+286*246:],[]byte("Sean"));copy(ch[8+286*246+23:],[]byte("Cartero"))
 copy(ch[8+303*246:],[]byte("Tempei"));copy(ch[8+303*246+23:],review26Encode("Vendedor de música"))
 music:=make([]byte,0x80);copy(music[0x18:],review26Encode("Reproducción aleatoria"))
 copy(music[0x30:],[]byte("description"))
 atlas:=make([]byte,132112);newAtlas:=append([]byte(nil),atlas...)
 for i:=1040;i<1072;i++{newAtlas[i]=1}
 names:=[]string{"InProgramTxtDB.dat","char.dat","music.dat","FontB0000.txp","untouched.dat"}
 fields:=[][]byte{db,ch,music,atlas,[]byte("keep")}
 raw:=make([]byte,16+32*len(names));put(raw,len(names));base:=len(raw)
 for i,n:=range names{copy(raw[20+32*i:],n);raw=append(raw,fields[i]...);put(raw[16+32*i:],len(raw)-base)}
 edits:=review30Members(raw,nil,review30FixturePlan(atlas,newAtlas))
 if len(edits)!=4{t.Fatal("members")}
 result:=rebuild(raw,edits)
 for k,v:=range edits{if !bytes.Equal(get(result,k),v){t.Fatal(k)}}
 if !bytes.Equal(get(result,"untouched.dat"),[]byte("keep")){t.Fatal("neighbor")}
}
