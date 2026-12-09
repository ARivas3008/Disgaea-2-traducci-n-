//go:build windows

package main
import(
 "runtime"
 "syscall"
 "unsafe"
)
var u=syscall.NewLazyDLL("user32.dll")
var c=syscall.NewLazyDLL("comdlg32.dll")
var mb=u.NewProc("MessageBoxW")
var open=c.NewProc("GetOpenFileNameW")
var extended=c.NewProc("CommDlgExtendedError")
var move=syscall.NewLazyDLL("kernel32.dll").NewProc("MoveFileW")
func publishNoReplace(src,dst string)error{r,_,e:=move.Call(uintptr(unsafe.Pointer(w(src))),uintptr(unsafe.Pointer(w(dst))));if r==0{return e};return nil}
func w(s string)*uint16{v,_:=syscall.UTF16PtrFromString(s);return v}
func message(s string,flags uintptr)uintptr{r,_,_:=mb.Call(0,uintptr(unsafe.Pointer(w(s))),uintptr(unsafe.Pointer(w("Disgaea 2 - Actualizador gráfico RC12F"))),flags);return r}
type ofn struct{
 Size uint32; Owner,Instance uintptr; Filter,CustomFilter *uint16; MaxCustomFilter,FilterIndex uint32
 File *uint16; MaxFile uint32; FileTitle *uint16; MaxFileTitle uint32
 InitialDir,Title *uint16; Flags uint32; FileOffset,FileExtension uint16; DefExt *uint16
 CustData,Hook uintptr; TemplateName *uint16; Reserved uintptr; Reserved2,FlagsEx uint32
}
func main(){
 runtime.LockOSThread()
 if message("Este actualizador complementa RC11T. Selecciona la ISO que ya generó RC11T.\n\nCrea una copia con 17 carátulas, FIN, nombres provisionales y prólogo aprobado; no cambia el guion ni DLC existentes.\n\nNo es un parcheador desde la ISO original.",0x41)!=1{return}
 filter:=[]uint16{'I','S','O',0,'*','.','i','s','o',0,0}
 buf:=make([]uint16,32768)
 o:=ofn{Size:uint32(unsafe.Sizeof(ofn{})),Filter:&filter[0],FilterIndex:1,File:&buf[0],MaxFile:uint32(len(buf)),Title:w("Seleccionar ISO ya parcheada con RC11T"),Flags:0x1000|0x800|0x80000|0x4}
 ret,_,_:=open.Call(uintptr(unsafe.Pointer(&o)))
 runtime.KeepAlive(filter);runtime.KeepAlive(buf)
 if ret==0 {if r,_,_:=extended.Call();r!=0{message("No se pudo abrir el explorador de archivos.",0x10)};return}
 path:=syscall.UTF16ToString(buf)
 result,e:=updateISO(path);if e!=nil{message("No se ha creado una ISO: "+e.Error(),0x10);return}
 message("20 recursos verificados. Nueva ISO:\n"+result,0x40)
}
