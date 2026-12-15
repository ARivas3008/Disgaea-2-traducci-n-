package main
import("fmt";"os";"path/filepath";"syscall";"unsafe";"runtime")
var user32=syscall.NewLazyDLL("user32.dll")
var dlg=syscall.NewLazyDLL("comdlg32.dll")
var kernel=syscall.NewLazyDLL("kernel32.dll")
func u(s string)*uint16{p,_:=syscall.UTF16PtrFromString(s);return p}
func msg(s string,flags uintptr)uintptr{v,_,_:=user32.NewProc("MessageBoxW").Call(0,uintptr(unsafe.Pointer(u(s))),uintptr(unsafe.Pointer(u("Disgaea 2 - RC13D P17B FULL experimental"))),flags);return v}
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
func choose(save bool,defaultName string,dlc bool)(string,error){
 buf:=make([]uint16,32768);copy(buf,syscall.StringToUTF16(defaultName))
 filter:=[]uint16{'I','S','O',' ','P','S','P',0,'*','.','i','s','o',0,'T','o','d','o','s',0,'*','.','*',0,0}
 o:=openFilename{Size:uint32(unsafe.Sizeof(openFilename{})),Filter:&filter[0],FilterIndex:1,File:&buf[0],MaxFile:uint32(len(buf)),DefExt:u("iso"),Flags:0x80000|0x800|0x8}
 name:="GetOpenFileNameW";o.Title=u("Selecciona la ISO japonesa original");o.Flags|=0x1000
 if dlc{o.Title=u("Selecciona PARAM.PBP dentro del DLC japones ULJS00183");filter=[]uint16{'P','B','P',0,'*','.','P','B','P',0,0};o.Filter=&filter[0];o.DefExt=u("PBP")}
 if save{name="GetSaveFileNameW";o.Title=u("Guardar la ISO traducida con un nombre nuevo");o.Flags &^=0x1000;o.Flags|=0x2}
 r,_,_:=dlg.NewProc(name).Call(uintptr(unsafe.Pointer(&o)));runtime.KeepAlive(buf);runtime.KeepAlive(filter);runtime.KeepAlive(o)
 if r==0{v,_,_:=dlg.NewProc("CommDlgExtendedError").Call();if v!=0{return "",fmt.Errorf("Error de explorador de archivos: 0x%x",v)};return "",nil}
 return syscall.UTF16ToString(buf),nil
}
func publish(a,b string)error{r,_,e:=kernel.NewProc("MoveFileW").Call(uintptr(unsafe.Pointer(u(a))),uintptr(unsafe.Pointer(u(b))));if r==0{return e};return nil}

type browseInfo struct{Owner,Root uintptr;Display,Title *uint16;Flags uint32;Callback,Param uintptr;Image int32}
func chooseFolder()(string,error){
 shell:=syscall.NewLazyDLL("shell32.dll");ole:=syscall.NewLazyDLL("ole32.dll")
 // BIF_RETURNONLYFSDIRS | BIF_NEWDIALOGSTYLE
 hr,_,_:=ole.NewProc("CoInitializeEx").Call(0,2);if int32(hr)<0{return "",fmt.Errorf("No se pudo iniciar el selector de carpetas")};defer ole.NewProc("CoUninitialize").Call()
 display:=make([]uint16,32768);bi:=browseInfo{Display:&display[0],Title:u("Selecciona la carpeta PADRE nueva para ULJS00183 traducido"),Flags:0x41}
 id,_,_:=shell.NewProc("SHBrowseForFolderW").Call(uintptr(unsafe.Pointer(&bi)));runtime.KeepAlive(bi);runtime.KeepAlive(display);if id==0{return "",nil};defer ole.NewProc("CoTaskMemFree").Call(id)
 buf:=make([]uint16,32768);r,_,_:=shell.NewProc("SHGetPathFromIDListW").Call(id,uintptr(unsafe.Pointer(&buf[0])));if r==0{return "",fmt.Errorf("Ruta de carpeta invalida")};return syscall.UTF16ToString(buf),nil
}
func main(){
 runtime.LockOSThread()
 if len(os.Args)==4&&os.Args[1]=="--dlc"{if e:=installDLC(os.Args[2],os.Args[3],func(string){});e!=nil{msg(e.Error(),16);os.Exit(1)};return}
 if len(os.Args)==3{if e:=install(os.Args[1],os.Args[2],func(string){});e!=nil{msg(e.Error(),16);os.Exit(1)};return}
 if msg("Parche acumulativo experimental P17B FULL.\nISO completa y DLC japones opcional (version P14 conservada).\nLos originales no se sobrescriben. ¿Continuar?",1|64)!=1{return}
 mode:=msg("¿Parchear la ISO japonesa original?\nSi: ISO y luego opcion DLC.\nNo: solo DLC.\nCancelar: salir.",3|64);if mode==2{return}
 if mode==6{
  source,e:=choose(false,"",false);if e!=nil{msg(e.Error(),16);return};if source==""{return}
  dest,e:=choose(true,filepath.Join(filepath.Dir(source),"Disgaea2_ES_P17B.iso"),false);if e!=nil{msg(e.Error(),16);return};if dest==""{return}
  if msg("Aplicar el parche y verificar la ISO completa?",1|64)!=1{return}
  var last string;if e=install(source,dest,func(s string){last=s});e!=nil{msg(e.Error(),16);return}
  msg("ISO parcheada correctamente.\n"+dest+"\n"+last,64)
 }
 if mode==7||msg("¿Parchear tambien el DLC japones original? (P14 conservado; requiere los 18 EDAT y PARAM.PBP)",4|64)==6{
  source,e:=choose(false,"",true);if e!=nil{msg(e.Error(),16);return};if source==""{return}
  parent,e:=chooseFolder();if e!=nil{msg(e.Error(),16);return};if parent==""{return}
  dest:=filepath.Join(parent,"ULJS00183")
  if msg("Crear DLC traducido en:\n"+dest+"\nDebe ser una carpeta nueva. No se modifica la carpeta original.",1|64)!=1{return}
  if e=installDLC(filepath.Dir(source),dest,func(string){});e!=nil{msg(e.Error(),16);return}
  msg("18 EDAT y PARAM.PBP verificados:\n"+dest+"\nDLC P14, sin certificacion en partida real.",64)
 }
}
