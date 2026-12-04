# Auditoría binaria de recuperación — base editorial V90-P07

Fecha: 2026-12-04. Base editorial: 51e101a344b0ff50eea9460ec0706aecb375a547. No se altera el guion ni se ejecuta betatesting.

## Fuente
ISO japonesa aportada por el usuario, ULJS00183, DISC_VERSION 1.02, 854360064 bytes, ZIP verificado CRC32 cb93904a, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. ISO9660: 417168 sectores de 2048 bytes, 47 archivos y 7 directorios; todos los límites comprobados y los 47 archivos leídos y hasheados. Se supera la limitación de tamaño descrita en las instrucciones, sin certificar identidad con una copia de referencia externa.

## Contenedores
| Contenedor | Registros |
|---|---:|
| MAPPACK.DAT | 287 |
| ANMPACK.DAT | 337 |
| SHORTANIMEPACK.DAT | 156 |
| CUTINPACK.DAT | 72 |
| TXPPACK.DAT | 220 |
| NISGFX.DAT | 4 |
| SCRIPTPACK.DAT | 34 |
| DEBUG.DAT | 1 |
| MODULE.DAT | 1 |
| Total | 1112 |

NISPACK: cabecera 16 bytes, contador LE en +12; registros de 44 bytes: nombre de 32 bytes, offset, tamaño, campo auxiliar de semántica no establecida. 1112/1112 dentro del contenedor, SHA-256 por recurso. 612 LZS descomprimidos sin error de longitud; 500 registros sin descompresión LZS. LZS: cabecera de 16 bytes, longitud de salida en +4, longitud de entrada menos cuatro en +8, byte de escape en +12; escape seguido por sí mismo representa literal, de otro modo distancia (decrementada si supera el escape) y longitud. Se comprobaron distancias y tamaños.
TXP: 224/224 reconstrucciones binarias idénticas, preservando cabecera, paleta e índices. No implica traducción ni edición.

## Mapas
253 contenedores LZS con tabla interna válida y 34 DATPSP directos. 969 componentes: 253 DATPSP, 252 MDA, 219 POS, 208 CHR, 22 MPD, 11 MDR, 3 TX2, 1 TXT. La tabla interna tiene cabecera de 16 bytes, contador inicial, entradas de 32 bytes con límite acumulado relativo al final de tabla y nombre de 28 bytes. Se comprueba el último límite contra el tamaño total decodificado. MP50109.txt es una configuración técnica MAKEFILE/TEXFILE, no diálogo. No se certifica aún revisión visual ni semántica de los 287 mapas.

## Sonido y audiovisual
SOUND_01_JP.DAT: 199557121 bytes, 5 entradas de tabla dentro del archivo. SOUND_02_JP.DAT: 16385 bytes, 6 entradas dentro del archivo. No se certifica decodificación semántica de voz. Los nueve PMF tienen cabecera PSMF y extensión de stream que termina exactamente al final del archivo; ICON1 versión 0014 y MOV00–MOV07 0015. No equivale a validar fotogramas o sincronía.

## Inscripciones prioritarias
Revisión de originales TXP a escala 2x y recortes 5x vecino más cercano, sin generación. No se encontraron duplicados binarios exactos de los cuatro recursos en los nueve NISPACK.
- bg312.txp: carteles con caracteres parciales; lectura completa pendiente.
- bg314.txp: recorte compatible con カ、カメラだ; referencia secundaria CM330 ("It's a Ca-Camera!"), no certificación independiente.
- bg315.txp: marcas de podios de pocos píxeles; indeterminado.
- tcg0003.txp: trazos sobre pergamino sin caracteres inequívocos; posible decoración, pendiente de clasificación definitiva.

## Continuidad y bloqueo
V90-P07 registra 1422/1704 bloques narrativos cotejados y 6108/6108 de sistema; global 7530/7812. Pendientes 282 narrativos. No se localizó en main el catálogo gráfico V77 de 267 entradas, los 104 subtítulos V89 ni los binarios modificados V87; no deben confundirse con las revisiones editoriales homónimas presentes en GitHub. Los estados gráficos 265/267 y subtítulos 88/104 se conservan como datos heredados no recertificados. No se modifican ISO, portadas, créditos, subtítulos ni parche. Manifiestos completos y reproductor se entregan localmente, sin distribuir ROM ni assets propietarios.

Alcance: auditoría estática de fuente y estructura, no cierre editorial ni ROM hacking integral.