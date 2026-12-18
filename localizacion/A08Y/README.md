# A08Y — PMF y familias de rótulos (experimental, 2026-12-18)

Base acumulativa A08X. No modificar la ISO original; el xdelta se aplica directamente sobre ella, no encima de A08X. Este es un checkpoint de desarrollo, no una versión definitiva aprobada. No incluye ISO, PMF originales, texturas originales ni recursos binarios del juego en el paquete de fuentes.

## Orden de trabajo y resultado

1. Se preserva MOV00 subtitulado en A08X; se implementan los otros siete MOV y el ICON1 animado, mediante la pista histórica V87 ES_integral de inscripciones visibles. 110 entradas, 25182 cuadros, 6762 sectores de audio idénticos. PSMF, sectorización, SCR, PTS decodificados, dimensiones, cantidad de fotogramas y tamaños idénticos. Recompresión H.264 de GOPs afectados, CRF 18/22. Avisos DTS repetido en MOV01 y MOV06 también presentes en sus originales, no pérdidas de cuadros. No se hizo una nueva transcripción de voz, diálogo o canto; los tiempos históricos muy breves (hasta 148 caracteres/s) requieren ajuste editorial y prueba humana.
2. Geografía: Atlas584 12 nombres, Atlas309 Gran río Daros en dos copias. Nimbus Sans Narrow Bold, nominal 22 px, factor horizontal 0.74, contornos de 1 y 2 px, misma máscara de cada nombre; el color legítimo depende de la paleta original. No sustituye la fuente original exacta; es un estándar nuevo. UV y tamaño de textura originales.
3. Otros recursos: Atlas223 tres inscripciones en tres copias, Atlas535/536 carta (17 px Nimbus Sans Narrow Bold Oblique); 10 atlases de noticias (24,39,144,171,360,393,477,479,507,524; encabezado 16 px factor .90, titular 17 px factor .85; dos temas adicionales); 5 placas de presentadores (23,38,394,476,510; 17 px factor .90; Usagi, Axel, Pleinair). Los rótulos trapezoidales y fondos de titulares se reconstruyen por muestreo de colores/filas originales; son aproximaciones visuales, no nuevos gráficos generados por IA. Variantes 476/510 son lineales; las demás swizzled, respetando el descriptor.
4. 23 planos de textura en 20 identificadores gráficos distintos fueron modificados dentro de sus tamaños nativos, con los índices y paletas originales. Ningún cambio fuera de los rangos enumerados respecto de A08X. Se conservaron también los carteles originales integrados en A08X, los glifos de combate, controles aprobados, textos y ajustes de rendimiento.
5. Quedan por revisar los cintillos de TV Atlas239/470, mensajes y efectos adicionales (p.ej. Atlas88,213,235,248,297,385,475,518,846 y bg302/bg315), recursos comprimidos y su activación real. No afirmar que todos los recursos visuales estén terminados. Reproducir en PPSSPP para validar aspecto, velocidad, transiciones y PMF; no se realizó prueba gráfica de juego en esta sesión. No se certifica rendimiento de 60 FPS.

## Reproducción

Python 3.12.16, Pillow y NumPy; FFmpeg 7.1.6 con libass y libx264 y fuentes DejaVu Sans y Nimbus Sans Narrow (URW), instaladas en las rutas que indican los scripts. Usar las mismas versiones para obtener hashes idénticos. Partir de la ISO JP con SHA-256 `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55` y xdelta A08X con SHA-256 `7a844624cbe3ce889749e4d101fc4043d8382985f44db6b841ee61d7d9921254`.

```sh
python reconstruct.py original-jp.iso A08X.xdelta A08X.iso
python extract_pmf.py original-jp.iso
python pmf_localize.py ICON1 MOV01 MOV02 MOV03 MOV04 MOV05 MOV06 MOV07
python geography.py A08X.iso
python other_transparent.py A08X.iso
python news.py A08X.iso
python presenters.py A08X.iso
python build_y.py A08X.xdelta original-jp.iso A08X.iso A08Y.xdelta A08Y.iso
```

El catálogo fijado `anm_info.json` se incluye como metadatos de referencia; `anm_catalog.py` puede regenerarlo usando el índice P14 histórico (no incluido). Los JSON y las pistas SRT son las entradas y resultados del trabajo. El xdelta de 76 975 811 bytes se reconstruyó y decodificó localmente con el lector VCDIFF, comprobando SHA-256 del resultado y cada intervalo sin cambios.

- SHA-256 xdelta: `7f05cf67e9f60ce124a22a3c168985fe737a115cc9747757cdeaa50e51593dd2`
- SHA-256 ISO resultante: `2e98b2b9e6160fe8d162d4097c5dce118e1aba1e45731f0bdb39de6034874cfa`
- ISO resultante: 862 797 824 bytes.
