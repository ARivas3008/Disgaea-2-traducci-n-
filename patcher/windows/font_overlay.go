package main

import(
 "bytes"
 "crypto/sha256"
 "encoding/binary"
 "encoding/hex"
 "errors"
 "io"
 "os"
 "path/filepath"
)

type FontOverlay struct{
 Patch
 Offset int64 `json:"offset"`
 SizeOffset int64 `json:"size_offset"`
 Capacity int64 `json:"capacity"`
}

// Prior ISO has already passed the authentic RC11O full-file SHA gate.
// Predict the new full-file hash independently from the old bytes and the
// verified, exact-size START replacement, then check the written result.
func applyFontISO(path string,p FontOverlay) error{
 if p.Offset!=511639552||p.SizeOffset!=52920||p.Capacity!=5012594||p.SourceSize<=0||p.TargetSize<=0||p.SourceSize>p.Capacity||p.TargetSize>p.Capacity{return errors.New("Extensión START incorrecta")}
 f,e:=os.OpenFile(path,os.O_RDWR,0);if e!=nil{return e};defer f.Close()
 st,e:=f.Stat();if e!=nil{return e};if st.Size()<p.Offset+p.Capacity{return errors.New("ISO incompleta")}
 var header [8]byte;if _,e=f.ReadAt(header[:],p.SizeOffset);e!=nil{return e}
 if binary.LittleEndian.Uint32(header[:4])!=uint32(p.SourceSize)||binary.BigEndian.Uint32(header[4:])!=uint32(p.SourceSize){return errors.New("Longitud START anterior incorrecta")}
 original:=make([]byte,p.Capacity);if _,e=f.ReadAt(original,p.Offset);e!=nil{return e}
 if hex.EncodeToString(hashBytes(original[:p.SourceSize]))!=p.SourceSHA||!bytes.Equal(original[p.SourceSize:],make([]byte,p.Capacity-p.SourceSize)){return errors.New("START anterior no coincide")}
 work,e:=os.MkdirTemp(filepath.Dir(path),".font-");if e!=nil{return e};defer os.RemoveAll(work)
 input:=filepath.Join(work,"source");if e=os.WriteFile(input,original[:p.SourceSize],0600);e!=nil{return e}
 sf,e:=checkFile(input,p.SourceSHA,p.SourceSize);if e!=nil{return e}
 output:=filepath.Join(work,"target");e=applyDelta(sf,output,p.Patch,nil);sf.Close();if e!=nil{return e}
 newStart,e:=os.ReadFile(output);if e!=nil{return e}
 newExtent:=make([]byte,p.Capacity);copy(newExtent,newStart)
 binary.LittleEndian.PutUint32(header[:4],uint32(p.TargetSize));binary.BigEndian.PutUint32(header[4:],uint32(p.TargetSize))
 h:=sha256.New()
 for _,r:=range []struct{start,end int64;replacement []byte}{{0,p.SizeOffset,header[:]},{p.SizeOffset+8,p.Offset,newExtent},{p.Offset+p.Capacity,st.Size(),nil}}{
  if _,e=io.Copy(h,io.NewSectionReader(f,r.start,r.end-r.start));e!=nil{return e};if _,e=h.Write(r.replacement);e!=nil{return e}
 }
 expected:=hex.EncodeToString(h.Sum(nil))
 if _,e=f.WriteAt(header[:],p.SizeOffset);e!=nil{return e}
 if _,e=f.WriteAt(newExtent,p.Offset);e!=nil{return e}
 if e=f.Sync();e!=nil{return e}
 if e=f.Close();e!=nil{return e}
 check,e:=checkFile(path,expected,st.Size());if e!=nil{return e};return check.Close()
}
func hashBytes(b []byte)[]byte{h:=sha256.Sum256(b);return h[:]}

func applyFontDLC(path string,prior Patch,overlays []Patch)error{
 var p *Patch
 for i:=range overlays{v:=&overlays[i];if v.First==prior.First&&v.Last==prior.Last&&v.SourceSHA==prior.TargetSHA&&v.SourceSize==prior.TargetSize{if p!=nil{return errors.New("Corrección DLC duplicada")};p=v}}
 if p==nil{return errors.New("Corrección DLC no disponible")}
 f,e:=checkFile(path,p.SourceSHA,p.SourceSize);if e!=nil{return e}
 tmp:=path+".font-new";e=applyDelta(f,tmp,*p,nil);f.Close();if e!=nil{return e}
 if e=os.Remove(path);e!=nil{return e};return os.Rename(tmp,path)
}
