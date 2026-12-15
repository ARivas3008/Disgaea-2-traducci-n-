package main
import("fmt";"os")
func publish(a,b string)error{return os.Link(a,b)}
func main(){progress:=func(s string){fmt.Println(s)};var e error;if len(os.Args)==4&&os.Args[1]=="--dlc"{e=installDLC(os.Args[2],os.Args[3],progress)}else if len(os.Args)==3{e=install(os.Args[1],os.Args[2],progress)}else{fmt.Fprintln(os.Stderr,"Uso: parcheador original.iso salida.iso | --dlc origen destino");os.Exit(2)};if e!=nil{fmt.Fprintln(os.Stderr,e);os.Exit(1)}}
