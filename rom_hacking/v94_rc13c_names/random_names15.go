package menus

import(
 "bytes"
 _ "embed"
 "encoding/binary"
 "encoding/json"
 "fmt"
 "os"
 "sort"
 "strings"
)

//go:embed random_names_es.txt
var randomNamesES string

func buildNames15(b []byte)[]byte{
 must(sum(b)=="98dc90017039e2fca8303df66b61587d753ff44ca52eedde6b1e9b845d2e8072","NAME original RC13B")
 must(sum([]byte(randomNamesES))=="b93582da987bd22e296e7150f8b04e8d83ff7dd38073c4218a443a2e3348468a","Lista de nombres RC13C")
 counts:=[]int{206,206,206,206,86};n:=0
 for i,c:=range counts{must(int(binary.LittleEndian.Uint16(b[2*i:]))==c,"Categoría de nombres");n+=c}
 names:=strings.FieldsFunc(randomNamesES,func(r rune)bool{return r=='|'||r=='\n'})
 must(len(names)==n&&n==910,"Inventario de nombres")
 base:=10+2*n;idx:=make([]int,n);offs:=make([]int,n)
 for i:=range idx{idx[i]=i;offs[i]=int(binary.LittleEndian.Uint16(b[10+2*i:]));must(offs[i]<len(b)-base,"Offset NAME")}
 sort.Slice(idx,func(i,j int)bool{return offs[idx[i]]<offs[idx[j]]})
 out:=make([]byte,len(b));copy(out[:10],b[:10]);pos:=base
 aliases:="áéíóúÁÉÍÓÚñÑüÜäàìùāō"
 for j,i:=range idx{
  if j>0{must(offs[idx[j-1]]<offs[i],"Offset duplicado")}
  s:=names[i];enc:=[]byte{}
  for _,c:=range s{
   if c>=32&&c<=126{enc=append(enc,byte(c));continue}
   found:=false
   for a,v:=range []rune(aliases){if c==v{enc=append(enc,0xf0,byte(0x40+a));found=true;break}}
   if c=='¡'{enc=append(enc,0xf0,0x54);found=true}
   if c=='¿'{enc=append(enc,0xf0,0x55);found=true}
   must(found,"Glifo NAME no disponible")
  }
  must(len(enc)>0&&len(enc)<=16&&pos+len(enc)+1<=len(out),"Longitud NAME")
  binary.LittleEndian.PutUint16(out[10+2*i:],uint16(pos-base));copy(out[pos:],enc);pos+=len(enc)+1
 }
 must(sum(out)=="96ceece07fa1a2c581b641cac9f075f012657d45930bd499dbaa259c6b518bfe","NAME RC13C")
 return out
}
func ApplyNames15(iso,reportPath string,update func(string,int))(err error){
 defer func(){if v:=recover();v!=nil{err=fmt.Errorf("RC13C: %v",v)}}()
 if update==nil{update=func(string,int){}}
 f,e:=os.OpenFile(iso,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 h,e:=hashFile(f);must(e==nil&&h=="401436ac809fe354294b3f648ffa6c25f5b8d7ed4e60ab3e2ad5fea9db8f52c5","ISO RC13B exacta")
 const nameoff int64=508067840
 const vmoff int64=518193152
 const vmsize int64=53108
 const vmcap=688*2048
 old:=readAt(f,nameoff,11324);newName:=buildNames15(old)
 v:=systemRead(f,vmoff,vmsize,vmcap)
 must(sum(v)=="f19f425d39826ab1d7ae1ee9032356973c8b1f82dce9a6ef20f3193320c009d1","VM RC13B")
 raw:=decode(v);original:=get(raw,"name.dat")
 must(len(original)==11328&&bytes.Equal(original[:11324],old)&&bytes.Equal(original[11324:],make([]byte,4)),"Copia de NAME")
 newMember:=append(append([]byte(nil),newName...),0,0,0,0)
 rr:=rebuild(raw,map[string][]byte{"name.dat":newMember});zz:=compress(rr,v)
 must(len(zz)==1391366&&sum(zz)=="cc81abf717ee426c42fbecb5613224e49b8b8e82c7cae3efafa16bc06c1520a9","VM RC13C")
 update("Integrando 910 nombres aleatorios...",92)
 writeAt(f,nameoff,newName);systemWrite(f,vmoff,vmsize,vmcap,zz)
 must(f.Sync()==nil,"Sincronización")
 h,e=hashFile(f);must(e==nil&&h=="fde23f09a9f30d5f2d997dacd1e8ab4d2126bc9f63924eecff8df71f92b31c65","ISO RC13C final")
 q:=map[string]any{"version":"RC13C experimental","output_sha256":h,"name_fields":910,"physical_copies":2,"runtime_certified":false,"release_allowed":false}
 b,e:=json.MarshalIndent(q,"","  ");if e!=nil{return e};return os.WriteFile(reportPath,b,0600)
}
