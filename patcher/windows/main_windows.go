//go:build windows

package main

import (
 "fmt"
 "image"
 _ "image/png"
 "runtime"
 "sync"
 "syscall"
 "unicode/utf16"
 "unsafe"
)

var (
 u=syscall.NewLazyDLL("user32.dll");g=syscall.NewLazyDLL("gdi32.dll")
 k=syscall.NewLazyDLL("kernel32.dll");sh=syscall.NewLazyDLL("shell32.dll")
 co=syscall.NewLazyDLL("ole32.dll");cd=syscall.NewLazyDLL("comdlg32.dll")
 hwnd uintptr
 bgPixels []byte
 bgWidth,bgHeight int
 mu sync.Mutex
 paths [3]string
 message="Selecciona la ISO japonesa y la carpeta de salida."
 busy bool
 pct int
 focus int
)
const bw=1194
const bh=747
type rect struct{L,T,R,B int32}
type point struct{X,Y int32}
type msg struct{H uintptr;M uint32;W,L uintptr;Time uint32;Pt point;Private uint32}
type paint struct{DC uintptr;Erase int32;Rc rect;Restore,Inc int32;Reserved [32]byte}
type wndclass struct{Size,Style uint32;Proc uintptr;ClsExtra,WndExtra int32;Inst,Icon,Cursor,Brush uintptr;Menu,Name *uint16;SmallIcon uintptr}
type bmiHeader struct{Size uint32;Width,Height int32;Planes,Bits uint16;Compression,SizeImage uint32;XP,YP int32;Used,Important uint32}
type bmi struct{Hdr bmiHeader;Colors [1]uint32}
type ofn struct{Size uint32;Owner,Inst uintptr;Filter,Custom *uint16;MaxCustom,FilterIndex uint32;File *uint16;MaxFile uint32;FileTitle *uint16;MaxTitle uint32;InitialDir,Title *uint16;Flags uint32;FileOffset,FileExt uint16;DefExt *uint16;Data,Hook uintptr;Template *uint16;Reserved uintptr;Reserved2,FlagsEx uint32}
type browse struct{Owner,Root uintptr;Display,Title *uint16;Flags uint32;Callback,Param uintptr;Image int32}
func call(d *syscall.LazyDLL,n string,a ...uintptr) uintptr{v,_,_:=d.NewProc(n).Call(a...);return v}
func ptr(v any) uintptr{switch x:=v.(type){case *rect:return uintptr(unsafe.Pointer(x));case *msg:return uintptr(unsafe.Pointer(x));case *paint:return uintptr(unsafe.Pointer(x));case *wndclass:return uintptr(unsafe.Pointer(x));case *bmi:return uintptr(unsafe.Pointer(x));case *ofn:return uintptr(unsafe.Pointer(x));case *browse:return uintptr(unsafe.Pointer(x));case *uint16:return uintptr(unsafe.Pointer(x));default:panic("bad pointer")}}
func wide(s string)*uint16{v,e:=syscall.UTF16PtrFromString(s);if e!=nil{panic(e)};return v}
func rgb(r,b,c int)uintptr{return uintptr(r|b<<8|c<<16)}
var white=rgb(255,255,255)
var cyan=rgb(28,137,165)
var dark=rgb(63,24,40)
var pink=rgb(169,58,93)
func width(h uintptr)(int,int){var r rect;call(u,"GetClientRect",h,ptr(&r));return int(r.R),int(r.B)}
type canvas struct{dc uintptr;w,h int}
func (c canvas)x(n int)uintptr{return uintptr(n*c.w/bw)}
func (c canvas)y(n int)uintptr{return uintptr(n*c.h/bh)}
func (c canvas)r(x,y,w,h int)rect{return rect{int32(c.x(x)),int32(c.y(y)),int32(c.x(x+w)),int32(c.y(y+h))}}
func (c canvas)round(x,y,w,h,rad int,fill,stroke uintptr,th int){
 brush:=call(g,"CreateSolidBrush",fill);pen:=call(g,"CreatePen",0,uintptr(th),stroke)
 ob:=call(g,"SelectObject",c.dc,brush);op:=call(g,"SelectObject",c.dc,pen)
 call(g,"RoundRect",c.dc,c.x(x),c.y(y),c.x(x+w),c.y(y+h),c.x(rad),c.y(rad))
 call(g,"SelectObject",c.dc,ob);call(g,"SelectObject",c.dc,op);call(g,"DeleteObject",brush);call(g,"DeleteObject",pen)
}
func (c canvas)text(s string,x,y,w,h,sz,weight int,color uintptr,flags uintptr){
 font:=call(g,"CreateFontW",uintptr(-int(c.y(sz))),0,0,0,uintptr(weight),0,0,0,1,0,0,5,0,ptr(wide("Segoe UI")))
 old:=call(g,"SelectObject",c.dc,font);call(g,"SetBkMode",c.dc,1);call(g,"SetTextColor",c.dc,color)
 r:=c.r(x,y,w,h);call(u,"DrawTextW",c.dc,ptr(wide(s)),^uintptr(0),ptr(&r),flags|0x800)
 call(g,"SelectObject",c.dc,old);call(g,"DeleteObject",font)
}
func (c canvas)folder(x,y int){
 pen:=call(g,"CreatePen",0,2,rgb(21,21,21));old:=call(g,"SelectObject",c.dc,pen)
 brush:=call(g,"GetStockObject",5);ob:=call(g,"SelectObject",c.dc,brush)
 pts:=[][2]int{{x,y+3},{x,y+25},{x+26,y+25},{x+26,y+8},{x+13,y+8},{x+9,y+3},{x,y+3}}
 call(g,"MoveToEx",c.dc,c.x(pts[0][0]),c.y(pts[0][1]),0)
 for _,p:=range pts[1:]{call(g,"LineTo",c.dc,c.x(p[0]),c.y(p[1]))}
 call(g,"SelectObject",c.dc,old);call(g,"SelectObject",c.dc,ob);call(g,"DeleteObject",pen)
}
func draw(dc uintptr,w,h int){
 if w<=0||h<=0{return}
 mem:=call(g,"CreateCompatibleDC",dc);bmp:=call(g,"CreateCompatibleBitmap",dc,uintptr(w),uintptr(h));old:=call(g,"SelectObject",mem,bmp)
 info:=bmi{Hdr:bmiHeader{Size:40,Width:int32(bgWidth),Height:-int32(bgHeight),Planes:1,Bits:32}}
 // Use an owned DIB section rather than passing Go-managed pixels to StretchDIBits.
 bgBrush:=call(g,"CreateSolidBrush",pink); rr:=rect{0,0,int32(w),int32(h)}
 call(u,"FillRect",mem,ptr(&rr),bgBrush);call(g,"DeleteObject",bgBrush)
 var pixels uintptr
 srcBmp:=call(g,"CreateDIBSection",mem,ptr(&info),0,uintptr(unsafe.Pointer(&pixels)),0,0)
 runtime.KeepAlive(&info)
 if srcBmp!=0&&pixels!=0{
  copy(unsafe.Slice((*byte)(unsafe.Pointer(pixels)),len(bgPixels)),bgPixels)
  srcDC:=call(g,"CreateCompatibleDC",mem)
  if srcDC!=0{
   oldSrc:=call(g,"SelectObject",srcDC,srcBmp)
   call(g,"SetStretchBltMode",mem,4)
   call(g,"StretchBlt",mem,0,0,uintptr(w),uintptr(h),srcDC,0,0,uintptr(bgWidth),uintptr(bgHeight),0xcc0020)
   call(g,"SelectObject",srcDC,oldSrc);call(g,"DeleteDC",srcDC)
  }
  call(g,"DeleteObject",srcBmp)
 }
 c:=canvas{mem,w,h}
 mu.Lock();p:=paths;status:=message;b:=busy;progress:=pct;f:=focus;mu.Unlock()
 labels:=[]string{"Ruta del juego japonés:","Ruta de DLC (opcional):","Ruta de salida:"}
 ph:=[]string{"Seleccionar ISO japonesa","Seleccionar carpeta ULJS00183","Seleccionar carpeta de salida"}
 ys:=[]int{335,447,559}
 for i,y:=range ys{
  c.text(labels[i],550,y-35,585,29,21,700,white,0x24)
  border:=cyan;th:=2;if f==i&&!b{border=rgb(255,209,114);th=3}
  c.round(550,y,592,65,65,white,border,th)
  v:=p[i];col:=dark;if v==""{v=ph[i];col=cyan}
  c.text(v,567,y,500,65,18,400,col,0x8024)
  c.folder(1080,y+17)
 }
 if p[1]!=""&&!b{c.text("Quitar",1041,414,100,25,15,600,white,0x26)}
 enabled:=!b&&p[0]!=""&&p[2]!=""
 btn:=rgb(104,30,56);if enabled{btn=rgb(71,25,49)}
 stroke:=btn;if f==3&&enabled{stroke=rgb(255,209,114)}
 c.round(924,648,218,55,22,btn,stroke,2)
 label:="Parchear";if b{label="Procesando..."};c.text(label,924,648,218,55,22,700,white,0x25)
 c.text(status,550,644,355,62,17,400,white,0x10)
 c.round(550,719,592,9,9,rgb(126,40,68),rgb(126,40,68),1)
 if progress>0{if progress>100{progress=100};c.round(550,719,592*progress/100,9,9,rgb(247,204,124),rgb(247,204,124),1)}
 call(g,"BitBlt",dc,0,0,uintptr(w),uintptr(h),mem,0,0,0xcc0020)
 call(g,"SelectObject",mem,old);call(g,"DeleteObject",bmp);call(g,"DeleteDC",mem)
}
func refresh(){call(u,"PostMessageW",hwnd,0x8001,0,0)}
func report(s string,p int){mu.Lock();message=s;pct=p;mu.Unlock();refresh()}
func chooseISO()string{
 buf:=make([]uint16,32768)
 filters:=utf16.Encode([]rune("ISO de PSP (*.iso)\x00*.iso\x00Todos los archivos (*.*)\x00*.*\x00\x00"))
 o:=ofn{Owner:hwnd,Filter:&filters[0],File:&buf[0],MaxFile:uint32(len(buf)),FilterIndex:1,Title:wide("Selecciona la ISO japonesa original"),Flags:0x80000|0x1000|0x800|0x8|0x02000000}
 o.Size=uint32(unsafe.Sizeof(o));if call(cd,"GetOpenFileNameW",ptr(&o))==0{return ""}
 return syscall.UTF16ToString(buf)
}
func chooseFolder(title string)string{
 name:=make([]uint16,260);b:=browse{Owner:hwnd,Display:&name[0],Title:wide(title),Flags:0x1|0x40|0x10}
 pid:=call(sh,"SHBrowseForFolderW",ptr(&b));if pid==0{return ""};defer call(co,"CoTaskMemFree",pid)
 path:=make([]uint16,32768);fn:=sh.NewProc("SHGetPathFromIDListEx");ok:=uintptr(0)
 if fn.Find()==nil{ok,_,_=fn.Call(pid,uintptr(unsafe.Pointer(&path[0])),uintptr(len(path)),0)}else{ok=call(sh,"SHGetPathFromIDListW",pid,uintptr(unsafe.Pointer(&path[0])))}
 if ok==0{return ""};return syscall.UTF16ToString(path)
}
func activate(i int){
 mu.Lock();if busy{mu.Unlock();return};focus=i;p:=paths;mu.Unlock()
 if i==3{
  if p[0]==""||p[2]==""{report("Selecciona la ISO japonesa y la salida.",0);return}
  mu.Lock();busy=true;message="Preparando...";pct=0;mu.Unlock();refresh()
  go func(){out,err:=runPatch(p[0],p[1],p[2],report)
   mu.Lock();busy=false;if err!=nil{message=err.Error();pct=0}else{message="Completado. "+out;pct=100};mu.Unlock();refresh()}()
  return
 }
 var s string
 switch i{case 0:s=chooseISO();case 1:s=chooseFolder("Selecciona la carpeta de DLC japoneses (ULJS00183)");case 2:s=chooseFolder("Selecciona la carpeta de salida")}
 if s!=""{mu.Lock();paths[i]=s;message="Listo para verificar y aplicar.";pct=0;mu.Unlock()};refresh()
}
func wnd(h uintptr,m uint32,w,l uintptr)uintptr{
 switch m{
 case 0x000F:
  var ps paint;dc:=call(u,"BeginPaint",h,ptr(&ps));a,b:=width(h);draw(dc,a,b);call(u,"EndPaint",h,ptr(&ps));return 0
 case 0x0014:return 1
 case 0x8001,0x0005:call(u,"InvalidateRect",h,0,0);return 0
 case 0x0202:
  a,b:=width(h);if a==0||b==0{return 0};x:=int(int16(l&0xffff))*bw/a;y:=int(int16((l>>16)&0xffff))*bh/b
  mu.Lock();locked:=busy;mu.Unlock();if locked{return 0}
  if x>=1041&&x<=1141&&y>=410&&y<445{mu.Lock();paths[1]="";mu.Unlock();refresh();return 0}
  if x>=550&&x<=1142{for i,k:=range []int{335,447,559}{if y>=k&&y<=k+65{activate(i);return 0}}}
  if x>=924&&x<=1142&&y>=648&&y<=703{activate(3);return 0}
 case 0x0100:
  if w==9||w==0x27||w==0x25{mu.Lock();if w==0x25{focus=(focus+3)%4}else{focus=(focus+1)%4};mu.Unlock();refresh();return 0}
  if w==13||w==32{mu.Lock();f:=focus;mu.Unlock();activate(f);return 0}
 case 0x0010:
  mu.Lock();b:=busy;mu.Unlock();if b{return 0};call(u,"DestroyWindow",h);return 0
 case 0x0002:call(u,"PostQuitMessage",0);return 0
 }
 return call(u,"DefWindowProcW",h,uintptr(m),w,l)
}
func main(){
 runtime.LockOSThread()
 call(u,"SetProcessDPIAware");call(co,"CoInitializeEx",0,2);defer call(co,"CoUninitialize")
 f,e:=bundle.Open("assets/background.png");if e!=nil{panic(e)};im,_,e:=image.Decode(f);f.Close();if e!=nil{panic(e)}
 r:=im.Bounds();bgWidth,bgHeight=r.Dx(),r.Dy();bgPixels=make([]byte,bgWidth*bgHeight*4)
 for y:=0;y<bgHeight;y++{for x:=0;x<bgWidth;x++{r,g,b,_:=im.At(x,y).RGBA();i:=(y*bgWidth+x)*4;bgPixels[i]=byte(b>>8);bgPixels[i+1]=byte(g>>8);bgPixels[i+2]=byte(r>>8)}}
 man,e:=readManifest();if e!=nil||man.Base==nil{message="Motor de parcheo no disponible en esta compilación."}else if man.DLCStatus!=""{message=man.DLCStatus}
 instance:=call(k,"GetModuleHandleW",0);class:=wide("Disgaea2PatcherRC12F");wc:=wndclass{Style:3,Proc:syscall.NewCallback(wnd),Inst:instance,Cursor:call(u,"LoadCursorW",0,32512),Name:class};wc.Size=uint32(unsafe.Sizeof(wc))
 if call(u,"RegisterClassExW",ptr(&wc))==0{panic("RegisterClassExW")}
 var area rect;call(u,"SystemParametersInfoW",0x30,0,ptr(&area),0)
 aw,ah:=int(area.R-area.L)-30,int(area.B-area.T)-65;cw,ch:=bw,bh;if cw>aw{cw=aw;ch=cw*bh/bw};if ch>ah{ch=ah;cw=ch*bw/bh}
 const style=0x00ca0000
 wr:=rect{0,0,int32(cw),int32(ch)};call(u,"AdjustWindowRectEx",ptr(&wr),style,0,0);ww,hh:=int(wr.R-wr.L),int(wr.B-wr.T)
 hwnd=call(u,"CreateWindowExW",0,ptr(class),ptr(wide("Disgaea 2 — Parcheador español (RC12F Beta)")),style,uintptr(int(area.L)+(int(area.R-area.L)-ww)/2),uintptr(int(area.T)+(int(area.B-area.T)-hh)/2),uintptr(ww),uintptr(hh),0,0,instance,0)
 if hwnd==0{panic(fmt.Sprintf("CreateWindowExW failed"))}
 call(u,"ShowWindow",hwnd,5);call(u,"UpdateWindow",hwnd)
 var m msg;for{v:=call(u,"GetMessageW",ptr(&m),0,0,0);if int32(v)<=0{break};call(u,"TranslateMessage",ptr(&m));call(u,"DispatchMessageW",ptr(&m))}
}
