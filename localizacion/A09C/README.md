# A09C — corrección acumulativa de A09B

Aplicar **solamente a la ISO japonesa original** (SHA-256 `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`). La salida conserva todas las integraciones de A09B y modifica únicamente tres intervalos: MOV00.PMF, START.DAT y EBOOT.BIN (ELF nativo). No distribuir ISO ni archivos comerciales intermedios.

## MOV00.PMF
El análisis detectó alternancia de SPS H.264 de Sony y x264; en el fotograma 1020 (~34.034 s, inicio musical) vuelve a cambiar el SPS. El A08Z había restaurado el empaquetado pero conservaba esta alternancia. A09C unifica SPS en los 66 GOP, reusando el tramo traducido de A08Z y recodificando los GOP restantes desde la fuente YUV previamente editada. Conserva los 3300 fotogramas, 480×272, 30000/1001 FPS, ~110.11 s, PTS por fotograma exactos, los 6814 PES de vídeo con sus posiciones y tamaños, 886 sectores de audio originales idénticos y cabecera PSMF original. Normaliza DTS de todos los PES PTS/DTS a PTS para el flujo sin B-frames. FFmpeg decodifica completamente sin errores. No confundir este hallazgo correlacional con una causa Android demostrada; no se ha probado el teléfono del usuario. Los demás ocho PMF permanecen intactos.

## Geometría
- DAÑO: alto de celda 24→28, Y=236→231. Sus mayúsculas blancas ocupan 12 de 18 filas, mientras TOTAL ocupa 14 de 18. Con 28 y 24 px de destino respectivamente, ambas tienen una altura útil nominal de 18,67 px. Se preserva atlas aprobado, paleta, coordenadas UV, anchura y columna numérica. No se generan imágenes por IA. La proyección de geometría no es una captura de combate.
- Ordenar: se detectó en partida de nivel 385 que PV de seis dígitos atravesaba el límite de la lista y su barra de desplazamiento. Marco 229→273 px, x=183, barra 412→456 px; se ajustan marco interior, selección, dibujo de lista/ancho de hit y campos numéricos. HP comienza en 374, con 80 px para diez dígitos. No se modifica la partida.
- Ampliación de controles música, ayuda orientación, título de votación, recepción de casillas y aviso portal judicial; rótulos y márgenes revisados.
- 12 registros de texto condensados con los índices originales y delimitadores nativos; formato %3d y símbolos de control conservados. START conserva tamaño exacto y los otros 20 miembros íntegros. 28 instrucciones MIPS inmediatas, sin bucles nuevos o llamadas adicionales.
- Análisis estático de 271 consumidores de texto: 39 candidatos de exceso antes, 14 después (incluye falsos positivos; no equivale al recuento global de errores del juego). No se modifican etiquetas dudosas ni otros recursos sin contexto.

## Reproducción
Requiere A09B xdelta/ISO, ISO JP, YUV de edición anterior (SHA-256 b8c8aecaffb64465d3afb3c73885f4dee38c2cd993e4464b8b2ead576f27257c; no redistribuido), Python 3, numpy, Pillow, g++, libx264/FFmpeg. Extraer MOV00 de ambas ISO en offset 375390208, 15771648 bytes; usar sólo insumos propios.
```sh
g++ -O3 exact_lzs.cpp -o exact_lzs
python repair_uniform.py MOV00_JP.PMF MOV00_A09B.PMF edited.yuv MOV00_uniform.pmf
python test_uniform.py MOV00_JP.PMF MOV00_uniform.pmf
python edits_c.py A09B.iso
python build_c.py A09B.xdelta JP.iso A09B.iso A09C.xdelta A09C.iso
python audit_menu.py A09C.iso
```
SHA-256 del xdelta A09C: fed754339df3cf6c205d63ac8a6c8c4941573c40e0b8e6a6443fc107655cff79.
SHA-256 ISO destino: 41981dde729c8f6c3c2e54fcde8dd9fef74138b5a7addb61a9e356747f2aedf1.
El generador reconstruyó el VCDIFF acumulativo y cotejó la ISO completa fuera de los tres intervalos registrados.

## Ejecución real de la ISO entregable
PPSSPP v1.20.4 Linux, renderizado por software, FrameSkip=4 para validación. ISO entregable A09C sin sustitución de vídeos, sin salto manual de la introducción. Inicio MOV00 51:15.757; fin audio 53:05.951; sceMpegFinish 53:06.151 (110.394 s). Se observó la canción subtitulada más allá de 34 s; menú principal operativo. Con una copia de partida JP nivel 385 se cargó el hub y se abrió Ordenar. El valor 172497 se ve íntegro y separado de la barra en la captura 0167. No se guardó la partida. Falta la prueba física Android y escena de combate para confirmar la escala visual de DAÑO; no se acredita rendimiento 60 FPS.
