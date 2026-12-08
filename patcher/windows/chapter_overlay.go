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
func applyChapterISO(path string) error {
 data,e:=bundle.ReadFile("assets/chapter_overlay.json");if e!=nil{return e}
 if chapterHash(data)!=chapterManifestSHA{return fmt.Errorf("Manifiesto de capítulos incorrecto")}
 var m struct {Format string `json:"format"`;Records []chapterRange `json:"records"`}
 if e=json.Unmarshal(data,&m);e!=nil{return e}
 if m.Format!="D2-CHAPTER-1"||len(m.Records)!=20{return fmt.Errorf("Inventario de capítulos inválido")}
 f,e:=os.OpenFile(path,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 st,e:=f.Stat();if e!=nil{return e}
 type change struct{r chapterRange;b []byte};var pending []change;var end int64
 for _,r:=range m.Records {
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
 for _,r:=range m.Records{b:=make([]byte,r.Size);if _,e=f.ReadAt(b,r.Offset);e!=nil{return e};if chapterHash(b)!=r.NewSHA{return fmt.Errorf("Verificación final incorrecta: %s",r.Name)}}
 return nil
}
