# A08Z — corrección de compatibilidad de MOV00.PMF

A08Y es la base. Problema reportado en Android: vídeo introductorio interrumpido al comenzar la canción. A08Y reinsertaba la canción desde el GOP que empieza en el fotograma 1020, ~34.03 s, reduciendo o desplazando paquetes PES e introduciendo relleno MPEG-PS. El decodificador FFmpeg por sí solo no acreditaba la compatibilidad del reproductor PSP. La revisión descubre diferencias de estructura correlacionadas con ese punto; no demuestra que sean la causa única del fallo en el dispositivo del usuario.

Se reconstruyen los 37 GOP correspondientes a la canción, conservando en su estructura original:
- Cabecera PSMF y tamaño 15 771 648 bytes.
- Los 4 285 paquetes de vídeo de la región revisada, sus posiciones, tamaños, timestamps PTS y orden de intercalación; en los GOP reencodificados los DTS se mantienen adaptados a que el H.264 no tiene reordenación de cuadros.
- 886 sectores de audio, idénticos al original, y SCR de todos los sectores.
- Las 66 tablas GOP, ajuste de longitud por unidad de acceso; relleno NAL estándar H.264 para conservar el presupuesto nativo sin desplazar los paquetes.
- Los 3300 fotogramas y sus PTS decodificados exactos, sin pérdida de duración.
- El vídeo inicial de advertencia y sus gráficos en español se conservan desde A08Y; no se reescriben los subtítulos aprobados.

Validación PPSSPP v1.20.4 Linux, vídeo real dentro del juego (renderer OpenGL software, audio de salida virtual, salto visual de fotogramas 4 para prueba). ISO de prueba SHA-256 idéntico al de la ISO reconstruida desde el xdelta A08Z. El vídeo reproduce el tramo de la canción, fotogramas observados alrededor de 36,25, 70,25, 90,25 y 109,50 segundos, llega a fin de audio y llama a sceMpegFinish, y muestra el menú principal. No se ha escuchado la salida de audio (sectores originales verificados) ni se ha probado el dispositivo Android del usuario ni una PSP física; no certificar 60 FPS ni otros PMF.

Datos de la prueba PPSSPP (extracto textual, no se incluye material original):
24:48:498 user_main    I[MPEG]: HLE/sceMpeg.cpp:312 First timestamp: 90000, Last timestamp: 9999900
24:48:498 user_main    I[MPEG]: HLE/sceMpeg.cpp:312 First timestamp: 90000, Last timestamp: 9999900
24:48:532 readThread   I[MPEG]: HLE/sceMpeg.cpp:312 First timestamp: 90000, Last timestamp: 9999900
26:38:693 user_main    W[MPEG]: HLE/sceMpeg.cpp:1671 Audio end reach. pts: 10007420 dts: 9909900
26:38:893 user_main    I[MPEG]: HLE/sceMpeg.cpp:1606 sceMpegFinish()

## Reproducción

Inputs: ISO JP original y A08Y xdelta autenticados; PMF original, PMF A08Y y YUV420p 480×272 del candidato previo A08W usado para recodificar los GOP que no encajan en los presupuestos originales. SHA-256 de edited.yuv: `b8c8aecaffb64465d3afb3c73885f4dee38c2cd993e4464b8b2ead576f27257c` (no se distribuye ese vídeo). El YUV ya era la fuente de la versión A08W; puede recuperarse de los recursos de trabajo históricos. FFmpeg 7.1.6, Python 3.12, libx264.

```sh
python reconstruct.py original-jp.iso A08Y.xdelta A08Y.iso
dd if=original-jp.iso of=MOV00_JP.PMF bs=2048 skip=183296 count=7701
dd if=A08Y.iso of=MOV00_Y.PMF bs=2048 skip=183296 count=7701
python repair_pmf.py MOV00_JP.PMF MOV00_Y.PMF edited.yuv MOV00_repaired.pmf
python normalize_dts.py MOV00_repaired.pmf MOV00_repaired_dts.pmf
python test_final_pmf.py MOV00_JP.PMF MOV00_repaired_dts.pmf
python build_z.py A08Y.xdelta original-jp.iso A08Y.iso A08Z.xdelta A08Z.iso MOV00_repaired_dts.pmf
```

Salida VCDIFF acumulativa desde JP; el cotejo completo garantiza que respecto de A08Y cambia únicamente MOV00.PMF. No incluye una ISO para distribuir, ni originales comerciales en el repositorio de fuentes. A08Z sigue siendo experimental para confirmar en Android.

SHA-256 original: `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`
SHA-256 A08Z xdelta: `389991e3bc4bbf9e994d1d7ef9f5120212fd00d4ad8e9b2add1b7121c7820a73`
SHA-256 ISO A08Z: `1b36d43b39f9b73ef4cd8a1c4a9147244e20b5f4c2a80ced67ce430970153c78`

## Control comparativo A08Y

Una segunda prueba Linux con A08Y, mismos ajustes, también alcanzó el final del MOV00. Por tanto, el defecto específico observado en Android no se reproduce en esta configuración Linux; A08Z es una corrección de compatibilidad fundamentada en restaurar el empaquetado nativo, no un diagnóstico causal confirmado para el teléfono. Requiere repetir el arranque en Android.
26:23:763 user_main    I[MPEG]: HLE/sceMpeg.cpp:312 First timestamp: 90000, Last timestamp: 9999900
26:23:763 user_main    I[MPEG]: HLE/sceMpeg.cpp:312 First timestamp: 90000, Last timestamp: 9999900
26:23:796 readThread   I[MPEG]: HLE/sceMpeg.cpp:312 First timestamp: 90000, Last timestamp: 9999900
28:13:957 user_main    W[MPEG]: HLE/sceMpeg.cpp:1671 Audio end reach. pts: 10007420 dts: 9909900
28:14:157 user_main    I[MPEG]: HLE/sceMpeg.cpp:1606 sceMpegFinish()
