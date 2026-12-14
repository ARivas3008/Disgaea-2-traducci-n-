// RC13D-P15E development only. Merge the P15 editorial resources and P15B
// native changes into one private candidate, without modifying any ISO.
package menus

import (
 "bytes"
 "encoding/json"
 "fmt"
 "os"
)

type review30RangePlan struct {
 Before string `json:"before"`
 After string `json:"after"`
 Ranges [][]json.RawMessage `json:"ranges"`
}
type review30Plan struct {
 SourceISO string `json:"source_iso"`
 ELF review30RangePlan `json:"elf"`
 Atlas review30RangePlan `json:"FontB0000.txp"`
 RuntimeCertified bool `json:"runtime_certified"`
 ReleaseAllowed bool `json:"release_allowed"`
}

type Review30Prepared struct {
 Start []byte
 Outer []byte
 ELF []byte
}

// Generate only the four changed START members together. Do not chain START
// replacements, which could discard previous changes to the same archive.
func review30Members(raw,elf []byte,atlasPlan review30RangePlan) map[string][]byte {
 atlas:=get(raw,"FontB0000.txp")
 must(len(atlas)==132112,"P15E atlas geometry")
 z:=review30ApplyRanges(atlas,atlasPlan)
 must(bytes.Equal(atlas[:1040],z[:1040]),"P15E palette/header modified")
 changed:=0
 for i,v:=range z {if v!=atlas[i]{changed++}}
 must(changed==32,"P15E unexpected ellipsis change count")
 return map[string][]byte{
  "InProgramTxtDB.dat":review26DB(get(raw,"InProgramTxtDB.dat"),elf),
  "char.dat":review26Char(get(raw,"char.dat"),elf,false),
  "music.dat":review26Music(get(raw,"music.dat"),elf),
  "FontB0000.txp":z,
 }
}
func review30ApplyRanges(b []byte,p review30RangePlan) []byte{
 must(len(p.Ranges)>0&&sum(b)==p.Before,"P15E resource preimage")
 z:=spacingEdits(b,p.Ranges)
 must(sum(z)==p.After,"P15E resource result")
 return z
}
func review30ELF(old []byte,p review30RangePlan) []byte{
 must(len(old)==3713152,"P15E ELF size")
 z:=review30ApplyRanges(old,p)
 // Only P06 callsites, P14 resident tail and segment size may be changed.
 // Header locations are derived from the existing program headers.
 ph:=le(old[28:])
 must(ph>=52&&ph+88<=len(old),"P15E program headers")
 seg:=ph+64
 must(le(old[seg+4:])==0x18a4d0&&le(old[seg+8:])==0x08d41000&&
      le(old[seg+16:])==19136&&le(old[seg+20:])==19136,"P15E resident segment")
 must(le(z[seg+16:])==19236&&le(z[seg+20:])==19236,"P15E new segment")
 allowed:=func(i int)bool{
  if i>=seg+16&&i<seg+24{return true}
  if i>=0x18ef90&&i<0x18ef90+100{return true}
  for _,off:=range []int{1065356,1066008,1068692}{
   if i>=off&&i<off+4{return true}
  }
  return false
 }
 for i,v:=range z{must(v==old[i]||allowed(i),"P15E unexpected ELF change")}
 for _,off:=range []int{1065356,1066008,1068692}{
  must(le(old[off:])==0x0e3512f7&&le(z[off:])==0x0e3516b0,"P15E title callsite")
 }
 must(bytes.Equal(z[0x18f000:],old[0x18f000:]),"P15E banks modified")
 return z
}

// BuildReview30 is intentionally NOT called by runPatch. The native geometry
// consumers and DLC corrections have not yet been implemented and verified.
// Native plan comes from review27_native.py on the exact private P14 ISO.
// All validation and compression run before returning any candidate resources.
func BuildReview30(iso,planPath string)(out *Review30Prepared,err error){
 defer func(){if v:=recover();v!=nil{out=nil;err=fmt.Errorf("RC13D-P15E: %v",v)}}()
 b,e:=os.ReadFile(planPath);if e!=nil{return nil,e}
 var p review30Plan
 must(json.Unmarshal(b,&p)==nil&&p.SourceISO==review26ISO&&
      p.ELF.Before==review26ELF&&!p.RuntimeCertified&&!p.ReleaseAllowed,"P15E native plan")
 f,e:=os.Open(iso);if e!=nil{return nil,e};defer f.Close()
 st,e:=f.Stat();must(e==nil&&st.Size()==862767104,"P14 exact size")
 h,e:=hashFile(f);must(e==nil&&h==review26ISO,"P14 exact ISO")
 elf:=readAt(f,859052032,3713152)
 must(sum(elf)==review26ELF,"P14 exact ELF")
 s:=startRead(f);raw:=decode(s)
 changes:=review30Members(raw,elf,p.Atlas)
 newRaw:=rebuild(raw,changes)
 start:=compress(newRaw,s)
 must(len(start)<=capStart&&bytes.Equal(decode(start),newRaw),"P15E START")
 outer:=review26Char(readAt(f,charOff,102176),elf,true)
 newELF:=review30ELF(elf,p.ELF)
 return &Review30Prepared{Start:start,Outer:outer,ELF:newELF},nil
}
