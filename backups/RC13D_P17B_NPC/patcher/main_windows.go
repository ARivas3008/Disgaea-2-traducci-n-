package main
import("fmt";"os";"path/filepath";"syscall";"unsafe";"runtime")
var user32=syscall.NewLazyDLL("user32.dll")
var dlg=syscall.NewLazyDLL("comdlg32.dll")
var kernel=syscall.NewLazyDLL("kernel32.dll")
func u(s string)*uint16{p,_:=syscall.UTF16PtrFromString(s);return p}
func msg(s string,flags uintptr)uintptr{v,_,_:=user32.NewProc("MessageBoxW").Call(0,uintptr(unsafe.Pointer(u(s))),uintptr(unsafe.Pointer(u("Disgaea 2 - RC13D P17B experimental"))),flags);return v}
type openFilename struct {
 Size uint32
 Owner,Instance uintptr
 Filter,CustomFilter *uint16
 MaxCustomFilter,FilterIndex uint32
 File *uint16
 MaxFile uint32
 FileTitle *uint16
 MaxFileTitle uint32
 InitialDir,Title *uint16
 Flags uint32
 FileOffset,FileExtension uint16
 DefExt *uint16
 CustData,Hook uintptr
 TemplateName *uint16
 Reserved uintptr
 ReservedFlags,FlagsEx uint32
}
func choose(save bool,defaultName string)(string,error){
 buf:=make([]uint16,32768);copy(buf,syscall.StringToUTF16(defaultName))
 filter:=[]uint16{'I','S','O',' ','P','S','P',0,'*','.','i','s','o',0,'T','o','d','o','s',0,'*','.','*',0,0}
 o:=openFilename{Size:uint32(unsafe.Sizeof(openFilename{})),Filter:&filter[0],FilterIndex:1,File:&buf[0],MaxFile:uint32(len(buf)),DefExt:u("iso"),Flags:0x80000|0x800|0x8}
 name:="GetOpenFileNameW";o.Title=u("Selecciona la ISO japonesa original");o.Flags|=0x1000
 if save{name="GetSaveFileNameW";o.Title=u("Guardar la ISO traducida con un nombre nuevo");o.Flags &^=0x1000;o.Flags|=0x2}
 r,_,_:=dlg.NewProc(name).Call(uintptr(unsafe.Pointer(&o)));runtime.KeepAlive(buf);runtime.KeepAlive(filter);runtime.KeepAlive(o)
 if r==0{v,_,_:=dlg.NewProc("CommDlgExtendedError").Call();if v!=0{return "",fmt.Errorf("Error de explorador de archivos: 0x%x",v)};return "",nil}
 return syscall.UTF16ToString(buf),nil
}
func publish(a,b string)error{r,_,e:=kernel.NewProc("MoveFileW").Call(uintptr(unsafe.Pointer(u(a))),uintptr(unsafe.Pointer(u(b))));if r==0{return e};return nil}
func main(){
 runtime.LockOSThread()
 if len(os.Args)==3{if e:=install(os.Args[1],os.Args[2],func(string){});e!=nil{msg(e.Error(),16);os.Exit(1)};return}
 if msg("Parche acumulativo experimental P17B.\nSelecciona la ISO japonesa original sin modificar. Se creara otra ISO, nunca se sobrescribira la original.\nEl proceso verifica todos los hashes. DLC externo no incluido.",1|64)!=1{return}
 source,e:=choose(false,"");if e!=nil{msg(e.Error(),16);return};if source==""{return}
 dest,e:=choose(true,filepath.Join(filepath.Dir(source),"Disgaea2_ES_P17B.iso"));if e!=nil{msg(e.Error(),16);return};if dest==""{return}
 if msg("Aplicar el parche y verificar la ISO completa?\nLa comprobacion puede tardar varios minutos. No cierres el programa.",1|64)!=1{return}
 var last string
 if e=install(source,dest,func(s string){last=s});e!=nil{msg(e.Error(),16);return}
 msg("ISO parcheada correctamente.\n"+dest+"\n"+last+"\nVersion experimental: falta betatesting visual.",64)
}
