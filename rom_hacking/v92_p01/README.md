# V92-P01 — Compilador textual y prueba nativa

[Game Script maestro](../../script/master/GAME_SCRIPT_MASTER.json) + [mapa de fuente](../../tools/font/v91_p01/glyph_manifest.json). El archivo GAME_SCRIPT_ES_V92_P01.bin es binario de trabajo, NO DAT/ISO: 8 bytes de magia D2ESB001, u32 LE cantidad, por registro 3 u32 LE (tipo 1 narrativa/2 sistema, offset absoluto, longitud), luego bytes textuales sin NUL. El orden es narrativa por sección, después sistema por recurso, exactamente como el JSON. Los metadatos se resuelven por posición desde el master fijado. Los nombres de hablante y LF narrativos siguen siendo editoriales, no instrucciones de máquina. No introducir este contenedor en la ISO.

7.812/7.812 textos codificados y comprobados por decodificación inversa con implementación de referencia JS; 1.100.867 bytes. CP932 estricto, mapa privado de V91-P01, alias 817C -> U+2212 (cuatro apariciones en el inventario; no se acepta U+FF0D en esta codificación editorial). No se certifica la interpretación de F0xx por el motor. El compilador Python se proporciona para reproducción independiente; verificar el SHA Git de salida contra 68b65531c87d47b79f0414ca5f038a790bf81a87.

## Uso desde la raíz del repositorio
```sh
python rom_hacking/v92_p01/compile_master.py compile salida.bin
python rom_hacking/v92_p01/compile_master.py verify salida.bin --decoded salida.json
python rom_hacking/v92_p01/compile_master.py native-probe START_JP.LZS START_JP_V91_P01.dec START_JP_PRUEBA.LZS --allow-partial
```

La prueba nativa usa START base original y el recurso descomprimido con fuente V91-P01 local. Verifica HABIT.dat (125 registros, stride 64, campo 32 bytes y terminador NUL), escribe 124 sin alterar datos no textuales, deja registro 121 original (35 bytes, capacidad 31) y conserva 17 de los 21 recursos; solo cambia HABIT y tres recursos de fuente. Se verificó localmente recompresión/descompresión LZS sobre el START original recuperado. El informe NATIVE_PROBE_QA.json documenta ese ensayo; no se distribuye START completo. No se ejecutó PPSSPP, no se modificó ISO, no se han reconstruido otras tablas, diálogos ni variantes DLC. La opción --allow-partial autoriza exclusivamente esta prueba.

Pendiente: interpretar los comandos, asociar las líneas editoriales a segmentos nativos, resolver desbordamientos por formato, certificar fuente y codificación en PPSSPP, compilar las variantes DLC preservando recursos exclusivos y reconstruir ISO. No reemplazar offsets antiguos sin verificar los bytes originales.
