package main
import("fmt";"os")
func publish(a,b string)error{return os.Link(a,b)}
func main(){if len(os.Args)!=3{fmt.Fprintln(os.Stderr,"Uso: parcheador original.iso salida.iso");os.Exit(2)};if e:=install(os.Args[1],os.Args[2],func(s string){fmt.Println(s)});e!=nil{fmt.Fprintln(os.Stderr,e);os.Exit(1)}}
