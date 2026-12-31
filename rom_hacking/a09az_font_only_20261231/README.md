# A09AZ — módulo tipográfico independiente (ULJS00183)

**Objetivo:** conservar exactamente la tipografía aprobada de A09AZ, separada
de la traducción integral. El xdelta adjunto se aplica a la ISO JP original,
no sobre A09AZ ni sobre otro juego. No contiene el banco TALK, DLC, cambios de
cuadros, alineación de NV, vídeos ni traducción de la interfaz. La ISO
resultante mantiene idioma japonés; los caracteres modificados son recursos
de fuente, no un nuevo corpus textual.

## Aplicación y extracción

Con xdelta3 instalado:
```sh
xdelta3 -d -s JP.iso Disgaea2_A09AZ_SOLO_FUENTE_JP.xdelta FONT_ONLY.iso
python export_typography.py FONT_ONLY.iso METRICAS.json --extract FUENTE_LOCAL
```
El extractor crea un directorio nuevo con los cuatro miembros nativos:
`fontB.fnt`, `fontB.ftd`, `FontB0000.txp`, `FontB0001.txp`. También acepta la
ISO A09AZ exacta. No contiene archivos originales del juego.

- ISO JP: SHA-256 `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`
- ISO A09AZ donante: `2d14661468e68f0f4097aadb73fbe6ec519b1c1c5ed182ab60576402c45834e4`
- ISO font-only reconstruida: `4dfa8e65e3114225e3fff6534cf3ed9703fb92e7d82a3de9eb448b2eaeb2ede2`
- xdelta: `3ec47d6364eb4b19522aacbf6792af0ac63ac8963a5721a6008d88897dbd5924`

## Qué transferir a otro proyecto

1. Atlas 4 bpp indexado, dos páginas de 512x512, celdas de 14x14; 36x36
   glifos por página. No reescalar, suavizar ni alterar índices/paleta.
2. FNT traduce el índice de código a identificador de glifo. FTD representa
   la métrica de avance: 15 menos el byte alto, si la métrica no es cero
   y su byte alto es menor que 15. Conservar el byte bajo también.
3. Espaciado óptico: mapa de 512 clases de entrada + matriz de 74 filas,
   32 bytes por fila, 4 ajustes de 2 bits por byte. Restar de 0 a 3 píxeles
   al avance según par. Aplicación de dibujo y medición deben ser coherentes.
   Replicar los guardas del código real (FTD[1]==0x0C00, avance mínimo y
   elegibilidad del siguiente carácter, incluyendo tokens L/R seguidos de cifra).
4. Espacio ASCII: ruta de dibujo conserva el cálculo flotante de A09AZ
   (factor 0.2 aplicado al valor nativo); la tabla de anchura mide 3 px.
   No confundir con el ancho completo japonés ni cambiar indiscriminadamente
   el interlineado.
5. Alturas: preservar los píxeles de cada glifo; A09AZ aplica un ajuste de
   origen Y de -1 a ÁÉÍÓÚÑÜ en la codificación F0. No desplazar dos veces.
   Las otras letras conservan su posición de dibujo y geometría aprobadas.
6. Mapear los 52 códigos latinos de ancho completo a ASCII al dibujar y medir,
   sin cambiar la cadena almacenada ni el cursor lógico de edición. El cursor
   visual mide el prefijo y la siguiente celda. F0 40..5B representa las
   extensiones: la tabla JSON incluye códigos y métricas. No convertir otros
   caracteres japoneses a ASCII.
7. Mantener separados los mecanismos específicos de paginación y localización.
   Este módulo no incorpora el resolutor de banco de A09AZ, ni sus punteros.

`FONTB_METRICAS.json` da el código, glifo, FTD, avance, clase de kerning,
ancho de medición, límites del trazo en el atlas y ajuste Y para ASCII y las
extensiones F0. Incluye las matrices de medición óptica. El modelo
`measure_latin` cubre texto ordinario soportado, no todo el lenguaje de
control de Disgaea. El listado de rutinas y hashes está en QA_FONT_ONLY.json.

Las direcciones que siguen **solamente** corresponden a ULJS00183:
- dibujo: 0x088A8BEC, ajuste vertical: 0x088A7F78;
- avance/kerning: 0x08D43690, espacio: 0x08D43708;
- clases/matriz: 0x08D43840; ancho de texto: 0x08912280;
- mapeo ancho completo: 0x08D4AEC0; cursor: 0x08D4AFF8.

En el juego de destino localizar equivalentes de las rutinas de renderizado,
medición, selección de fuente, decodificación y cursor y adaptar el formato
de textura, tablas y direcciones. **No aplicar el xdelta de Disgaea directamente
a ninguna otra ISO**; construir desde la base del otro juego e integrar las
reglas con su propio motor. El proceso no requiere modificar la traducción
o imponer cambios en sus cuadros de diálogo.

## Reconstrucción (desarrollo)

Python 3.11+, compilador C++:
```sh
g++ -O3 -std=c++17 lzs_encode_compat.cpp -o lzs_encode_compat
python build_font_only.py JP.iso A09AZ.iso JP_clean.elf build ./lzs_encode_compat
python verify_accents.py build/FONT_ONLY.iso
```
JP_clean.elf es el EBOOT original previamente desencriptado, no el archivo
cifrado de la ISO. Se verifica su hash exacto
`630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77`.
El generador solo acepta las tres entradas auténticas. Si el nuevo START
comprimido no cabe, lo reubica al final de ISO y actualiza su entrada ISO9660.

## QA

- Aplicación VCDIFF independiente con reconstrucción byte a byte y SHA-256.
- 45 archivos ISO sin cambios y 17 miembros no tipográficos de START sin cambios.
- Los cuatro miembros FontB coinciden exactamente con A09AZ.
- Se conservan todos los bytes físicos originales fuera de cuatro intervalos
  declarados (metadatos de volumen, entradas EBOOT y START, contenido EBOOT).
- Simulación de la rutina MIPS vertical: 65 536 códigos; solo siete ajustes.
- PPSSPP Linux 1.20.4: arranque registrado, 32 segundos de ejecución sin
  error de acceso inválido registrado. No equivale a validación visual de
  todos los menús ni a prueba en el juego de destino.
