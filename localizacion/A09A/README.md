# A09A — recursos visuales restantes
Base acumulativa A08Z, SHA-256 ISO 1b36d43b39f9b73ef4cd8a1c4a9147244e20b5f4c2a80ced67ce430970153c78.

14 identificadores del catálogo P14 editados; 15 instancias de recursos al incluir anm0231.lzs en SHORTANIMEPACK; 15 intervalos ISO. Se conserva el tamaño de la ISO, las paletas, UV, transformaciones y animaciones de los atlas. En los fondos/placas se modifican índices de píxel mediante fuentes libres Nimbus y restauración local determinista, sin generación por IA. No se añaden texturas de mayor resolución. Todos los 9 PMF son idénticos a A08Z, incluidos sus encabezados y streams.

- Atlas88 (CUL/PABLE) y Atlas213 (DIFI/CUL/TAD): segmentos según tracks nativos.
- Atlas518: prefijos APROB/RECHAZ y sufijo ADO según grupos 9/10, votos y título.
- Atlas239/470: titulares semanales. Atlas235/297: ataque e indicadores, conservando sprites.
- Atlas248/385: marca provisional y etiquetas de claqueta, conservando título y firma.
- bg302/bg314/bg315 y Atlas469/475: anotaciones, papel, concurso y felicitación.
- Atlas846: candidato de nivel, mira y ayuda excluido al detectar una regresión del menú principal. START y su registro ISO se conservan exactamente como A08Z. No aplicar el candidato hasta resolver el problema de puesta en marcha.

Nota: los fondos de TV requieren restauración local de píxeles tapados por la tipografía; no es posible recuperar el arte oculto exacto. La nota se traduce provisionalmente como ¡Una cámara!; pendiente de confirmar contexto. PENDIENTES.tsv contiene 11 identificadores no integrados por falta de lectura inequívoca, firmas/pictogramas o marca técnica, y una observación sobre un recurso editado. No se declara traducción completa del juego ni aprobación de estos assets. No hay pruebas de todas las escenas ANM ni de FPS en dispositivo Android.

## Reproducción
Requisitos: Python 3, Pillow, NumPy, SciPy, g++, fuentes URW Base35 NimbusSansNarrow-Bold.otf, NimbusSansNarrow-BoldOblique.otf y NimbusRoman-Bold.otf. El ZIP no incluye ISO, atlas de origen ni streams. Antes, aplicar el delta acumulativo A08Z a la ISO japonesa original. Las rutas pueden ser absolutas.
```sh
export CATALOG=/ruta/Disgaea2_P14_Recursos_Visuales_JP_EN.zip
g++ -O3 lzs_encoder.cpp -o lzs_encoder
python edit_a.py /ruta/A08Z.iso
python build_a.py /ruta/A08Z.xdelta /ruta/JP.iso /ruta/A08Z.iso A09A.xdelta A09A.iso
python qa_a.py /ruta/A08Z.iso A09A.iso
```
Revisar report_a.json, qa_a.json y PENDIENTES.tsv. La salida se verifica por SHA-256 y comparación de todos los bytes externos a los intervalos autorizados.

## Validación PPSSPP 1.20.4 (Linux, renderizado por software)
Candidato con START editado: vídeo inicial hasta el final, pero menú principal mostró textos de otra pantalla. Se descartó ese cambio y se reconstruyó desde A08Z. Compilación entregable: el PMF inicial reproduce la sección musical y llega al menú principal con «Empezar / Continuar / Opciones» correctos, observado en captura 0133. No se ha validado el audio físico ni la ejecución de cada escena editada; no es una prueba de framerate de Android. Se reprodujeron exactamente los 15 intervalos a partir del código fuente.
