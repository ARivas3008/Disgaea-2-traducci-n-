# RC13D-P17B — concordancia NPC y parche acumulativo experimental

## Corrección
START char.dat 448: Directora -> Director; Directora competente -> Director competente.
START char.dat 455: Casera -> Casero; token ~@0025@~ conservado, banco ELF ID25: Administradora de la pensión -> Administrador de la pensión.
START char.dat 476: Directora -> Director (segunda aparición del mismo nombre).
Los originales japoneses 敏腕ディレクター y 長屋の管理人 no marcan género. El código 1 coincide con Adell/Axel y el 2 con Rozy/Etna; la elección de masculino se basa en esta evidencia estructural, no en confirmación narrativa independiente. Se mantiene la semántica de las traducciones previas. El título ID25 pasa de 166 a 159 px; se actualiza su entrada de medida en el helper P17. START comprimido aumenta 35 bytes dentro de los sectores ya asignados, actualizando ambos endian de longitud; ningún LBA cambia. Solo START y EBOOT difieren de P17A; otros 45 archivos idénticos.

## Verificación
- 896 títulos, 84 marcadores; 1792 simulaciones MIPS nuevamente PASS, 7 cambios de fila, 51 desplazamientos, extremo derecho máximo 464 px. Render nativo sustituido por stubs; sin visualización NPC real.
- Nuevo motor Go con 22 capas y 71 deltas de capa, más delta base. Prueba Linux desde ISO JP original: todos los hashes por capa y final correctos. Reconstrucción íntegra coincide con candidata P17B.
- Rechaza ISO de tamaño incorrecto, destino existente e intento de sobrescribir la original; SHA de original conservado.
- Cross-build Windows x64 sin CGO correcto; usa GetOpenFileNameW / GetSaveFileNameW y MoveFileW sin reemplazar. No se ejecutó el EXE ni se verificó el selector en Windows.
- Fuentes engine.go, main_windows.go y main_linux.go comprobadas por blob Git idénticas a las de compilación.
- No se ejecutó P17B en PPSSPP. Sin certificación visual de NPC/Asamblea ni estabilidad global del ELF. No incluye DLC externo. No se afirma que recursos gráficos de trabajos paralelos fuera de la cadena P15Z–P17B estén integrados.

## Identidad
ISO original SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55 (854360064 B).
ISO final SHA-256 5f9f9907ceca671ee4d06b6a6cff3911e06b0a85d007750faef04c97276c421c (862769152 B).
EXE Windows SHA-256 fc0d27167ba204f7456aea9e122cc27cc1d1e008e934e20810e3af9b680f0d72 (12307456 B).
ZIP fuentes y deltas SHA-256 ab27b16e3b10b1a06d83e17f5fe09ff346250529e28764389e33ae3fccc9b677 (10058718 B).
Manifiesto embebido SHA-256 352c7700709b85f49db24afcdb642f970d9725af8d75a24387ccc035597807b1.

## Distribución y reproducción
EXE autónomo desde ISO JP original, no requiere P15Z instalado. ZIP de fuentes/deltas y EXE entregados en la conversación; no se han subido los binarios de distribución al repositorio (conector sin carga directa de archivos locales grandes). En la rama acumulativa se publica reconstrucción P17B, motor Go completo y generador de recursos. Para regenerar assets con prepare_assets.py se requiere EXE P15Z auténtico y las dos ISOs P15Z/P17B exactas producidas con las herramientas anteriores. Compilar en patcher con GOOS=windows GOARCH=amd64 CGO_ENABLED=0 y go build -trimpath -ldflags="-s -w -H=windowsgui". No se distribuye ISO comercial completa. Versión experimental, no certificada.
