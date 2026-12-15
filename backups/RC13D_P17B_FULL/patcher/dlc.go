package main
import("bytes";"compress/gzip";"encoding/base64";"encoding/binary";"encoding/hex";"encoding/json";"fmt";"io";"os";"path/filepath")
type DLCVariant struct {
 First int `json:"first"`; Last int `json:"last"`; OriginalSHA string `json:"original_sha"`; OriginalSize int64 `json:"original_size"`; Delta string `json:"delta"`; DeltaSHA string `json:"delta_sha"`; MidSHA string `json:"mid_sha"`; MidSize int64 `json:"mid_size"`; Font string `json:"font"`; FontSHA string `json:"font_sha"`; FontSize int64 `json:"font_output_size"`; FinalSHA string `json:"final_sha"`; FinalSize int64 `json:"final_size"`
}
type DLCManifest struct {Variants []DLCVariant `json:"variants"`; Legacy map[string]string `json:"legacy_assets"`; ParamSHA string `json:"param_sha"`}
type MemberPlan struct {Before string `json:"before"`; After string `json:"after"`; Replacement string `json:"replacement"`; Ranges [][]json.RawMessage `json:"ranges"`}
type StartPlan struct {Before string `json:"before"`; After string `json:"after"`; Size int `json:"size"`; Members map[string]MemberPlan `json:"members"`}
type DLCPlan struct {First int `json:"first"`; Last int `json:"last"`; Input string `json:"input_edat"`; Output string `json:"output_edat"`; Start StartPlan `json:"start"`}
type Plan struct {DLC []DLCPlan `json:"dlc"`}
func check(ok bool,msg string)error {if !ok{return fmt.Errorf("%s",msg)};return nil}
func unzip(data []byte)([]byte,error){z,e:=gzip.NewReader(bytes.NewReader(data));if e!=nil{return nil,e};defer z.Close();return io.ReadAll(io.LimitReader(z,64<<20))}
func readPlan(name string,m DLCManifest)(Plan,error){var p Plan;b,e:=asset(name,m.Legacy[name]);if e!=nil{return p,e};raw,e:=unzip(b);if e!=nil{return p,e};e=json.Unmarshal(raw,&p);return p,e}
func deltaBytes(input []byte,name,dsha string,size int64)([]byte,error){d,e:=asset(name,dsha);if e!=nil{return nil,e};var out bytes.Buffer;e=delta(bytes.NewReader(input),int64(len(input)),d,&out,size);return out.Bytes(),e}
func lzsDecode(s []byte)([]byte,error){
 if len(s)<16||string(s[:4])!="dat\x00"||int(binary.LittleEndian.Uint32(s[8:]))!=len(s)-4{return nil,fmt.Errorf("LZS invalido")}
 size:=int(binary.LittleEndian.Uint32(s[4:]));if size>32<<20{return nil,fmt.Errorf("LZS demasiado grande")};m:=s[12];o:=make([]byte,0,size)
 for i:=16;i<len(s);{b:=s[i];i++;if b!=m{o=append(o,b)}else{if i>=len(s){return nil,io.ErrUnexpectedEOF};d:=int(s[i]);i++;if d==int(m){o=append(o,m)}else{if i>=len(s){return nil,io.ErrUnexpectedEOF};n:=int(s[i]);i++;if d>int(m){d--};if d<=0||d>len(o)||n==0||len(o)+n>size{return nil,fmt.Errorf("Copia LZS invalida")};for j:=0;j<n;j++{o=append(o,o[len(o)-d])}}};if len(o)>size{return nil,fmt.Errorf("LZS exceso")}}
 if len(o)!=size{return nil,fmt.Errorf("LZS longitud")};return o,nil
}
// Native non-overlapping V93-S02 algorithm, ported from compress.cpp.
func lzsEncode(a,header []byte)[]byte{
 m:=int(header[12]);out:=append([]byte(nil),header[:16]...);head:=make([]int,65536);prev:=make([]int,256)
 for i:=range head{head[i]=-1};for i:=range prev{prev[i]=-1}
 h:=func(p int)int{return ((int(a[p])*251+int(a[p+1]))*251+int(a[p+2]))&65535}
 insert:=func(p int){if p+2<len(a){k:=h(p);prev[p&255]=head[k];head[k]=p}}
 for p:=0;p<len(a);{
  best,dist:=0,0
  if p+2<len(a){maxlen:=len(a)-p;if maxlen>254{maxlen=254};for q:=head[h(p)];q>=0&&p-q<=254;q=prev[q&255]{cap:=maxlen;if p-q<cap{cap=p-q};if cap<4||a[q]!=a[p]||a[q+1]!=a[p+1]||a[q+2]!=a[p+2]{continue};k:=3;for k<cap&&a[q+k]==a[p+k]{k++};if k>best{best=k;dist=p-q;if k==maxlen{break}}}}
  step:=1;if best>=4{d:=dist;if d>=m{d++};out=append(out,byte(m),byte(d),byte(best));step=best}else{out=append(out,a[p]);if int(a[p])==m{out=append(out,a[p])}}
  for k:=0;k<step;k++{insert(p+k)};p+=step
 }
 binary.LittleEndian.PutUint32(out[4:],uint32(len(a)));binary.LittleEndian.PutUint32(out[8:],uint32(len(out)-4));return out
}
func patchMember(old []byte,p MemberPlan)([]byte,error){
 if hash(old)!=p.Before{return nil,fmt.Errorf("Hash miembro original")}
 var out []byte
 if p.Replacement!=""{b,e:=base64.StdEncoding.DecodeString(p.Replacement);if e!=nil{return nil,e};out,e=unzip(b);if e!=nil{return nil,e}}else{
  out=append([]byte(nil),old...)
  for _,r:=range p.Ranges{if len(r)!=3{return nil,fmt.Errorf("Rango invalido")};var off int;var bs,cs string
   if e:=json.Unmarshal(r[0],&off);e!=nil{return nil,e};if e:=json.Unmarshal(r[1],&bs);e!=nil{return nil,e};if e:=json.Unmarshal(r[2],&cs);e!=nil{return nil,e}
   b,e:=hex.DecodeString(bs);if e!=nil{return nil,e};c,e:=hex.DecodeString(cs);if e!=nil{return nil,e}
   if off<0||off>len(out)||len(b)>len(out)-off||len(b)!=len(c)||!bytes.Equal(out[off:off+len(b)],b){return nil,fmt.Errorf("Rango de miembro invalido")};copy(out[off:],c)
  }
 }
 if hash(out)!=p.After{return nil,fmt.Errorf("Hash miembro traducido")};return out,nil
}
func patchStart(s []byte,p StartPlan)([]byte,error){
 if hash(s)!=p.Before{return nil,fmt.Errorf("Hash START original")}
 raw,e:=lzsDecode(s);if e!=nil{return nil,e};if len(raw)<16{return nil,io.ErrUnexpectedEOF}
 n:=int(binary.LittleEndian.Uint32(raw));h:=16+32*n;if n<1||n>1000||h>len(raw){return nil,fmt.Errorf("Indice START invalido")}
 out:=append([]byte(nil),raw[:h]...);pos:=h;seen:=map[string]bool{}
 for i:=0;i<n;i++{t:=16+32*i;end:=h+int(binary.LittleEndian.Uint32(raw[t:]));name:=string(bytes.TrimRight(raw[t+4:t+32],"\x00"));if end<pos||end>len(raw)||seen[name]{return nil,fmt.Errorf("Indice miembro invalido")};seen[name]=true
  b:=raw[pos:end];if mp,ok:=p.Members[name];ok{b,e=patchMember(b,mp);if e!=nil{return nil,fmt.Errorf("%s: %w",name,e)}}
  out=append(out,b...);binary.LittleEndian.PutUint32(out[t:],uint32(len(out)-h));pos=end
 }
 if pos!=len(raw){return nil,fmt.Errorf("START sobrante")};for name:=range p.Members{if !seen[name]{return nil,fmt.Errorf("Miembro ausente: %s",name)}}
 enc:=lzsEncode(out,s);if len(enc)!=p.Size||hash(enc)!=p.After{return nil,fmt.Errorf("Hash START final")};decoded,e:=lzsDecode(enc);if e!=nil||!bytes.Equal(decoded,out){return nil,fmt.Errorf("Roundtrip START")};return enc,nil
}
func patchEDAT(ed []byte,p DLCPlan)([]byte,error){
 if hash(ed)!=p.Input||len(ed)<16||string(ed[:8])!="NISPACK\x00"{return nil,fmt.Errorf("Hash EDAT original")}
 n:=int(binary.LittleEndian.Uint32(ed[12:]));if n<1||n>1000||16+44*n>len(ed){return nil,fmt.Errorf("Indice EDAT")}
 for i:=0;i<n;i++{t:=16+44*i;name:=string(bytes.TrimRight(ed[t:t+32],"\x00"));if name!="start_jp.lzs"{continue}
  off:=int(binary.LittleEndian.Uint32(ed[t+32:]));size:=int(binary.LittleEndian.Uint32(ed[t+36:]));if off<16+44*n||off>len(ed)||size!=len(ed)-off{return nil,fmt.Errorf("START no final")}
  s,e:=patchStart(ed[off:],p.Start);if e!=nil{return nil,e};out:=append([]byte(nil),ed[:off]...);binary.LittleEndian.PutUint32(out[t+36:],uint32(len(s)));out=append(out,s...);if hash(out)!=p.Output{return nil,fmt.Errorf("Hash EDAT final")};return out,nil
 }
 return nil,fmt.Errorf("START ausente")
}
func legacyManifest()(DLCManifest,error){var m DLCManifest;b,e:=assets.ReadFile("assets/dlc_manifest.json");if e!=nil{return m,e};e=json.Unmarshal(b,&m);if e!=nil{return m,e};if len(m.Legacy)!=73||len(m.Variants)!=5{return m,fmt.Errorf("Inventario anterior incompleto")};for n,h:=range m.Legacy{if _,e=asset(n,h);e!=nil{return m,e}};return m,nil}
func installDLC(src,dest string,progress func(string))error{
 m,e:=legacyManifest();if e!=nil{return e}
 a,e:=readPlan("system13_plan.json.gz",m);if e!=nil{return e};b,e:=readPlan("bank14_plan.json.gz",m);if e!=nil{return e}
 if len(a.DLC)!=5||len(b.DLC)!=5{return fmt.Errorf("Plan DLC incompleto")}
 param,e:=os.ReadFile(filepath.Join(src,"PARAM.PBP"));if e!=nil{return e};if hash(param)!=m.ParamSHA{return fmt.Errorf("PARAM.PBP japones incorrecto")}
 if _,e=os.Lstat(dest);!os.IsNotExist(e){return fmt.Errorf("Destino DLC ya existe")}
 type result struct{name string;data []byte};results:=[]result{{"PARAM.PBP",param}};next:=0
 for j,v:=range m.Variants{
  if v.First!=next||v.Last<=v.First||v.Last>18||a.DLC[j].First!=v.First||a.DLC[j].Last!=v.Last||b.DLC[j].First!=v.First||b.DLC[j].Last!=v.Last{return fmt.Errorf("Variantes incorrectas")};next=v.Last
  var input []byte
  for i:=v.First;i<v.Last;i++{name:=fmt.Sprintf("DL_JP_%02d.EDAT",i);raw,e:=os.ReadFile(filepath.Join(src,name));if e!=nil{return e};if int64(len(raw))!=v.OriginalSize||hash(raw)!=v.OriginalSHA{return fmt.Errorf("DLC original incorrecto: %s",name)};if i==v.First{input=raw}}
  progress(fmt.Sprintf("DLC %02d-%02d: traduccion y fuente",v.First,v.Last-1))
  out,e:=deltaBytes(input,v.Delta,v.DeltaSHA,v.MidSize);if e!=nil{return e};if hash(out)!=v.MidSHA{return fmt.Errorf("DLC delta intermedio")}
  out,e=deltaBytes(out,v.Font,v.FontSHA,v.FontSize);if e!=nil{return e}
  out,e=patchEDAT(out,a.DLC[j]);if e!=nil{return e};out,e=patchEDAT(out,b.DLC[j]);if e!=nil{return e}
  if int64(len(out))!=v.FinalSize||hash(out)!=v.FinalSHA{return fmt.Errorf("DLC final incorrecto")}
  for i:=v.First;i<v.Last;i++{results=append(results,result{fmt.Sprintf("DL_JP_%02d.EDAT",i),out})}
 }
 if next!=18||len(results)!=19{return fmt.Errorf("DLC incompleto")}
 if e=os.Mkdir(dest,0755);e!=nil{return e};ok:=false;written:=[]string{};defer func(){if !ok{for _,n:=range written{os.Remove(n)};os.Remove(dest)}}()
 for _,r:=range results{path:=filepath.Join(dest,r.name);f,e:=os.OpenFile(path,os.O_WRONLY|os.O_CREATE|os.O_EXCL,0644);if e!=nil{return e};written=append(written,path);_,e=f.Write(r.data);ce:=f.Close();if e!=nil{return e};if ce!=nil{return ce};read,e:=os.ReadFile(path);if e!=nil||hash(read)!=hash(r.data){return fmt.Errorf("Verificacion de escritura DLC: %s",r.name)}}
 ok=true;progress("18 DLC P14 y PARAM.PBP verificados");return nil
}
