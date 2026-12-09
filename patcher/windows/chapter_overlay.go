package main

import (
 "bytes"
 "compress/zlib"
 "crypto/sha256"
 "encoding/base64"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "io"
 "os"
)

const chapterManifestSHA = "d6c3bc625e64bcd3c2cdd220c68db4de9e0b32c53dece5e8357fea3aa3cd699b"

type chapterRange struct {
 Name string `json:"name"`
 Offset int64 `json:"offset"`
 Size int `json:"size"`
 OldSHA string `json:"sha256_original"`
 NewSHA string `json:"sha256_modified"`
 XOR string `json:"xor_zlib_base64"`
}
func chapterHash(b []byte) string { h:=sha256.Sum256(b);return hex.EncodeToString(h[:]) }

// Run only on the patcher's private staging file, after the RC11T font layer.
// Reject conflicts before writing any resource; idempotent for exact matches.
func loadChapterRanges() ([]chapterRange,error) {
 data,e:=bundle.ReadFile("assets/chapter_overlay.json");if e!=nil{return nil,e}
 if chapterHash(data)!=chapterManifestSHA{return nil,fmt.Errorf("Manifiesto de capítulos incorrecto")}
 var m struct {Format string `json:"format"`;Records []chapterRange `json:"records"`}
 if e=json.Unmarshal(data,&m);e!=nil{return nil,e}
 if m.Format!="D2-CHAPTER-1"||len(m.Records)!=20{return nil,fmt.Errorf("Inventario de capítulos inválido")}
 approved,e:=bundle.ReadFile("assets/approved_prologue.json");if e!=nil{return nil,e}
 if e=replaceApprovedPrologue(m.Records,approved);e!=nil{return nil,e}
 return m.Records,nil
}

// Retain the legacy graphic-only updater entry point. The cumulative RC12P
// engine must skip the provisional name.txp and install texture + MIPS together.
func applyChapterISO(path string) error {return applyChapterISOFiltered(path,false)}
func applyChapterISOWithoutNames(path string) error {return applyChapterISOFiltered(path,true)}
func applyChapterISOFiltered(path string,skipNames bool) error {
 records,e:=loadChapterRanges();if e!=nil{return e}
 f,e:=os.OpenFile(path,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 st,e:=f.Stat();if e!=nil{return e}
 type change struct{r chapterRange;b []byte};var pending []change;var end int64
 for _,r:=range records {
  if r.Name=="name.txp"&&skipNames{continue}
  if r.Offset<end||r.Size<=0||r.Size>131072||r.Offset>st.Size()-int64(r.Size){return fmt.Errorf("Rango inválido: %s",r.Name)};end=r.Offset+int64(r.Size)
  old:=make([]byte,r.Size);if _,e=f.ReadAt(old,r.Offset);e!=nil{return e}
  h:=chapterHash(old);if h==r.NewSHA{continue};if h!=r.OldSHA{return fmt.Errorf("Conflicto de recurso: %s",r.Name)}
  raw,e:=base64.StdEncoding.DecodeString(r.XOR);if e!=nil{return e};z,e:=zlib.NewReader(bytes.NewReader(raw));if e!=nil{return e}
  delta,e:=io.ReadAll(io.LimitReader(z,int64(r.Size)+1));ce:=z.Close();if e!=nil{return e};if ce!=nil{return ce};if len(delta)!=r.Size{return fmt.Errorf("Longitud incorrecta: %s",r.Name)}
  for i:=range old{old[i]^=delta[i]};if chapterHash(old)!=r.NewSHA{return fmt.Errorf("Hash de salida incorrecto: %s",r.Name)}
  pending=append(pending,change{r,old})
 }
 for _,c:=range pending{if _,e=f.WriteAt(c.b,c.r.Offset);e!=nil{return e}}
 if e=f.Sync();e!=nil{return e}
 for _,r:=range records{if r.Name=="name.txp"&&skipNames{continue};b:=make([]byte,r.Size);if _,e=f.ReadAt(b,r.Offset);e!=nil{return e};if chapterHash(b)!=r.NewSHA{return fmt.Errorf("Verificación final incorrecta: %s",r.Name)}}
 return nil
}

// RC12F: replace (never append) the historical prologue range before preflight.
// The other 19 records, including chapter cards, FIN and the speaker atlas,
// remain byte-for-byte unchanged in the pinned RC11V manifest.
const approvedPrologueManifestSHA = "5840a3beccc25b54fad56654e9392089eba817bc5d48c23afc7aecf8dad8b3a8"
func replaceApprovedPrologue(records []chapterRange, data []byte) error {
 if chapterHash(data)!=approvedPrologueManifestSHA{return fmt.Errorf("Manifiesto del prólogo aprobado incorrecto")}
 var a struct {Format string `json:"format"`;Original string `json:"original_sha256"`;Records []chapterRange `json:"records"`}
 if e:=json.Unmarshal(data,&a);e!=nil{return e}
 if a.Format!="D2-CHAPTER-1"||a.Original!="afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55"||len(a.Records)!=1{return fmt.Errorf("Inventario del prólogo inválido")}
 n:=a.Records[0]
 if n.Name!="anm7101.dat/block1/plane0"||n.Offset!=610682240||n.Size!=131072||n.OldSHA!="4d5f2a5d10fd12b0421be45dafd790498882f602e008f06df3eb00d016c26dad"||n.NewSHA!="b42fcd5829a0f24c9e4143a22cf490d41a1ad746fd3b7cf73eeeff128d086d36"{return fmt.Errorf("Rango del prólogo aprobado incorrecto")}
 index:=-1
 for i,r:=range records {
  if r.Name==n.Name {
   if index!=-1||r.Offset!=n.Offset||r.Size!=n.Size||r.OldSHA!=n.OldSHA||r.NewSHA!="26e43154d49ecdf2a6cf5f1063ee7d40cb69b8a0b4789ef20c3706a4d4d35f44"{return fmt.Errorf("Conflicto de manifiesto del prólogo")}
   index=i
  }
 }
 if index<0{return fmt.Errorf("Falta el prólogo histórico")}
 records[index]=n
 return nil
}
