package main
import ("archive/zip";"io";"os";"path/filepath";"fmt")
func installDLCZip(src,dest string, progress func(string))error {
 if _,e:=os.Lstat(dest);!os.IsNotExist(e){return fmt.Errorf("Destino ZIP ya existe")}
 dir,e:=os.MkdirTemp(filepath.Dir(dest),"dlc-stage-");if e!=nil{return e};defer os.RemoveAll(dir)
 folder:=filepath.Join(dir,"ULJS00183")
 if e=installDLC(src,folder,progress);e!=nil{return e}
 f,e:=os.OpenFile(dest,os.O_CREATE|os.O_EXCL|os.O_WRONLY,0600);if e!=nil{return e}
 ok:=false;defer func(){f.Close();if !ok{os.Remove(dest)}}()
 w:=zip.NewWriter(f)
 entries,e:=os.ReadDir(folder);if e!=nil{return e}
 for _,ent:=range entries {r,e:=os.Open(filepath.Join(folder,ent.Name()));if e!=nil{return e};out,e:=w.Create("ULJS00183/"+ent.Name());if e==nil{_,e=io.Copy(out,r)};r.Close();if e!=nil{return e}}
 if e=w.Close();e!=nil{return e};if e=f.Close();e!=nil{return e};ok=true;return nil
}
