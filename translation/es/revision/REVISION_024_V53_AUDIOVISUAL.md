# V53 — Auditoría audiovisual de la ISO japonesa

ISO original suministrada: 854360064 bytes, SHA256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55 (recalculado en esta fase). No se modificó la ISO. Se entregan aparte los inventarios TSV y láminas JPG en Disgaea2_V53_auditoria_audiovisual.zip; no se publica material audiovisual propietario en GitHub.

## Contenedores
Se verificó directorio ISO9660 (47 archivos). NISPACK: cabecera de 16 bytes, contador LE32 en 0xC, registros de 44 bytes (nombre de 32 bytes y 3 valores LE32: offset relativo al paquete, longitud y valor adicional sin semántica certificada). 1112 entradas en nueve paquetes, incluidas 34 de SCRIPTPACK y una de DEBUG y MODULE cada uno. Para cada entrada: nombre, índice, offset relativo y absoluto, tamaño, SHA256, primeros 16 bytes y valor adicional. No hay rangos fuera del contenedor ni solapamientos en los nueve paquetes.

| Paquete | Entradas | LZS |
|---|---:|---:|
| ANMPACK | 337 | 131 |
| SHORTANIMEPACK | 156 | 156 |
| CUTINPACK | 72 | 72 |
| MAPPACK | 287 | 253 |
| TXPPACK | 220 | 0 |
| NISGFX | 4 | 0 |
| Total audiovisual | 1076 | 612 |

Los 612 LZS se descomprimieron hasta el tamaño de salida declarado (98085968 bytes en conjunto); cero errores. Algoritmo observado: firma dat NUL, tamaño de salida LE32 en 4, tamaño empaquetado en 8, escape en 12, flujo a partir de 16; escape repetido emite literal, si no lee distancia (restar 1 cuando excede al escape) y longitud, copia hacia atrás con solapamiento. El manifiesto incluye hash de salida. La descompresión no certifica interpretación de las órdenes de animación ni correspondencia con ataques.

## Texturas
De las 224 entradas TXP en TXPPACK y NISGFX, se reconstruyeron 223 matrices RGBA (220 de TXPPACK y 3 de NISGFX). Cabecera de 16 bytes, ancho y alto LE16, paletas RGBA de 16 o 256 entradas y mapa lineal de índices de 4 u 8 bits, con nibble bajo primero. CommonColor.txp presenta estructura de paleta distinta (128x8 y campo de 17 frente a 256): queda pendiente de interpretación, no es un fallo de los otros 223.
Familias de las 220 texturas de TXPPACK: 114 bg, 89 bup, 8 tcg, 7 wbg, una name y una bgb. Se prepararon ocho láminas de contacto y una de texturas especiales. Las matrices de Particle/ToonShade/NisAnmShadow son recursos técnicos, no ilustraciones narrativas.

Hallazgo: name.txp contiene nombres rasterizados, incluidos Adell, Rozy, Rozalin, Hanako, Taro, los padres, Axel, director, Etna, Laharl, Flonne, escuadrón Prinny, Tink, Fubuki, Yukimaru, hombre/mujer enmascarados, dos rótulos distintos de Zenon y tiburón. Se amplió y leyó la diferencia gráfica entre 魔王ゼノン y 魔王ゼノソ (ン frente a ソ); preservar ambas variantes, con Zenoso provisional, no normalizarlas silenciosamente. El segundo no apareció como ゼノソ en el guion JP V3 al buscarlo: revisar activación y motivo exacto. wbg11.txp contiene logotipo de juego. tcg0007 tiene bocadillo que requiere revisión de detalle. Las 22 etiquetas de name y el logotipo de wbg11 están en V53_TEXTO_RASTER.tsv. No se retocaron imágenes.

## Sonido
SOUND_01_JP: tabla de cinco grupos (cuatro contenedores internos de 3,15,3940 y 91 registros, y centinela de 1 byte). SOUND_02_JP: seis grupos (1,1,1,1,3 registros, y centinela de 1 byte). Cada tabla usa contador LE32 y pares offset/longitud LE32; cero rangos incorrectos y cero solapamientos. Inventario total: 4058 filas, 4029 RIFF/WAVE, 18 otros (entre ellos cabeceras PPHD), 9 vacíos de 1 byte y 2 centinelas exteriores. WAVE extensible: 3939 mono y 90 estéreo, 44100 Hz, block align 280. Se probó ffprobe y decodificación ffmpeg en seis muestras (grupo 2 índices 0,1000,2000,3938; grupo 3 índices 0,89): ATRAC3plus; salida exitosa de decodificador con avisos de DTS no monótono al muxer null. No se certifica audio sin defectos ni se escucharon todas las pistas. El índice de banco sonoro no equivale a BGM ID ni a hablante. Clasificar PPHD y vincular audio a scripts, comparar Miabel y letras sigue pendiente.

Nueve PMF: sus cabeceras PSMF declaran dos streams, e000 y bd00 (vídeo y privado de audio). Se amplía inventario V52, no se ha decodificado el audio privado ni se certifica activación. Los fotogramas de V52 siguen siendo muestras, no inspección de toda la duración.

## Criterio de cierre
Inventario de paquetes y descompresión LZS completos para los contenedores examinados. No equivale a revisión cultural completa de todos los sprites, cut-ins, ataques, mapas, sonidos, vídeos y texto gráfico. Falta interpretación y asociación de animación con habilidad, revisión visual semántica completa, identificación/escucha de voces y canciones, extracción de audio PMF, START_JP.LZS y recursos de arranque aún no inventariados en esta fase, y activación en PPSSPP. No se ha integrado traducción ni se han ejecutado pruebas de juego.
