# RC12S — Actualizador acumulativo experimental
Entrega parcial: ejecutable autónomo Windows x64 para ISO RC12P o RC12Q-B exacta; no es un parcheador desde JP original. Mantener RC12P y DLC anteriores, que este actualizador no modifica. No se declara release_allowed=true ni se fusiona la rama canónica.

## Uso
Seleccionar ISO RC12P (SHA 6b2d7f548e167065ec56587ed8beca5ecf3754f9396900008893a052e31d7160) o RC12Q-B (SHA 4f6693e6c90e1349ae7bd4dc7911829ea03d5bc4d71d31df404378313da5058b) de 862767104 bytes, elegir carpeta de salida y pulsar Parchear. Se genera una carpeta independiente con ISO y QA_RC12S.json. La fuente original queda intacta. Si no coincide cualquier pin o START excede su asignación, se rechaza la integración y se elimina la salida provisional.

## Compilación
Go 1.21+; en patcher/rc12s:
```powershell
$env:GO111MODULE="off"
$env:GOOS="windows"
$env:GOARCH="amd64"
$env:CGO_ENABLED="0"
go build -trimpath -ldflags="-H windowsgui -s -w" -o Disgaea2_RC12S_Actualizador_Acumulativo.exe engine.go main_windows.go
```
Ejecutable local entregado: 2208256 bytes, SHA-256 3ed8363a15fc065d52dcbb731a0fac7b2e16f9c263c0709da66c54ac38a6bc4a. PE32+ x64, subsistema GUI, sin dependencias Python ni C++ de usuario. El manifiesto GitHub se regeneró de las fuentes editoriales y plan (mayúsculas/minúsculas hex pueden diferir sin alterar payload). El ZIP fuente local contiene los bytes exactos compilados. No se publicó ROM, EDAT ni delta comercial.

## Prueba y límites
La copia disponible del ZIP JP mide 305577984 bytes; su cabecera declara 404886462 bytes comprimidos más cabecera. Falta la cola (sin directorio ZIP). Se extrajo solo prefijo diagnóstico de 536010106 bytes, sin rellenar ni certificar la ISO. No se encontró el respaldo RC12P completo. No se pudo probar la ruta completa de actualización RC12P/RC12Q-B ni Windows real ni PPSSPP RC12S.
Go test -v engine.go engine_test.go con D2_FIXTURE apuntando al prefijo local: 3/3 PASS. START original verificado, recompresión exacta; DB Q y ambas tablas NPC verificadas contra hashes de auditoría; START diagnóstico NPC 5012985 bytes (rechazable); prueba combinada sobre START original 5012980 bytes SHA 4d504e2939dad802f172f763bb0c480445fb83c12ea28a8c8bd0d574260ae2d8, excede capacidad 5012594. No equivale al START acumulativo, que requiere comprobación en ejecución. Prueba de entrada inválida y roundtrip sintético PASS. No se afirma que la ventana de proximidad ya se renderice en español.
