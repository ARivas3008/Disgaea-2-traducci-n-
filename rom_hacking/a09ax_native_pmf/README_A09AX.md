# A09AX — corrección acumulativa de vídeos de Asamblea Oscura

Candidata para validación del usuario, 2026-12-31. Base A09AU acumulativa sobre ISO ULJS00183 japonesa original. A09AV fue diagnóstico con anuncios japoneses; A09AW fue una prueba fallida que solo modificó el DPB. Ninguna se usa como fuente para A09AX.

## Causa demostrada

El savestate aportado utilizaba la biblioteca MPEG real de PSP cargada por PPSSPP 2.0.2, distinta de la implementación HLE de pruebas anteriores. En MOV02 (Infinite Loop) A09AU sale del vídeo en el fotograma presentado 355, sin botón ni bandera skip, cuando al entrar al grupo 356 sceVideocodecDecode devuelve dos imágenes y sceMpegAvcDecode retorna 0x806101FE. El decodificador entrega los fotogramas según CPB/DPB y reconoce la secuencia de temporización a través de SPS/VUI/SEI. Los grupos originales Sony y los grupos editados x264 tenían relojes distintos: por ejemplo el CPB en el IDR 356 era 118 en JP, 0 en AU; DPB 2 frente a 0; diferente HRD y VUI. Solo cambiar DPB a 2 no bastó (A09AW volvió a fallar en 355). El intro había sido codificado de manera homogénea y no tenía las transiciones de temporización mixtas que causaban el error.

## Solución

Conservar todos los NAL de imagen y el prefijo de cada SPS necesario para interpretar los slices. Restaurar VUI/HRD y los SEI de temporización CPB/DPB de los correspondientes AU japoneses; en segmentos muy ajustados compactar el timecode opcional sin alterar CPB/DPB/pic_struct. Redistribuir exclusivamente relleno y comentario de codificador, respetando los anclajes PES anteriores y actualizando tamaños de AU. No recomprimir imágenes. Preservar los siete flujos de audio exactamente y los restantes bytes de ISO, incluidos EBOOT, intro MOV00, ICON1, traducción, gráficos. DLC de A09AU permanecen iguales.

## QA

- Reproducción con el savestate real: A09AU 355/5037; A09AW 355/5037; **A09AX 5037/5037**, estado 54 al volver al juego, skip y máscaras de botones a cero, descarga de módulo real después del final.
- Verificación independiente con ffmpeg: 24 748/24 748 fotogramas y todos los NAL de imagen idénticos a A09AU; 6 644 sectores de audio intactos. 514 GOP examinados. PTS y estructura de paquetes no cambiados respecto de A09AU.
- Ensayo directo de parser+decodificador libavcodec 61 con algoritmo de entrega de PPSSPP 2.0.2: control A09AU MOV02 devuelve 2 imágenes en ocho llamadas, primera en AU 356; A09AX, 0 llamadas múltiples en los siete anuncios, una imagen final drenada en cada uno, total 24 748. Fuente de comportamiento: PPSSPP v2.0.2 Core/HW/AvcDecoder.cpp, DecodePictures. Esto no sustituye el recorrido del juego con firmware real para los otros seis. No se certifica PSP física ni Android.
- VCDIFF reconstruido íntegramente y comparado con la ISO destino. Ver A09AX_PATCH_QA.json.
- Experimento de relanzamiento de películas desde un estado posterior a la descarga de la PRX no es válido porque este entorno no dispone de firmware para volver a cargarla; se mezcló el estado real con HLE. No se contabiliza como prueba del juego.

## Reproducción

Copiar esta carpeta como `work/video_qa` dentro del espacio de desarrollo, colocar `JP.iso`, `A09AU.iso`, y el delta acumulativo A09AU bajo `work/out/`. También copiar los módulos `iso9660.py`, `compose.py`, `vcdiff.py` al directorio `work/` (se incluyen en `helpers/`). Requisitos Python 3, ffmpeg/libavcodec 61/libavutil 59.

Desde `work/video_qa`: `python fix_native_timing.py`, `python audit_native_timing.py`, `python audit_decoder_cadence.py`, `python build_a09ax.py`. El paso de auditoría dinámica del estado requiere una copia privada del savestate del usuario y PPSSPP 2.0.2, no publicada. Los informes suministrados registran los resultados.

El delta final se entrega privadamente; SHA-256 y tamaño constan en el manifiesto. No se publican ISO, DLC comerciales, vídeo, audio, firmware o savestates.
