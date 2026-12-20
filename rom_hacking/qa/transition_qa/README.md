# A09H — auditoría de transiciones, secuencias y archivos

Fecha: 19/12/2026. Continuación de [la incidencia PMF](../A09H_PMF_SKIP_20261219.md) reportada por el usuario. Se conserva A09H; no se generó una nueva candidata ni se dieron por aprobadas todas sus transiciones.

## Identidad de los insumos

- ULJS00183, revisión 1.02. ISO JP original SHA-256: `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`.
- ISO A09H SHA-256: `3dce3b5841fdcdd56db9d39ac90378cbb615bbfe232b650e4a28fcb2489bc0c6`.
- PPSSPP SDL v1.20.4 Linux, GLES/GL mediante EGL offscreen software. Resolución capturada 480×272. Perfiles limpios separados. El save state previo de PPSSPP v2.0.1 no se empleó; la prueba con esa versión permanece bloqueada.
- Las pruebas se ejecutaron desde el inicio real de cada ISO. La ISO y las texturas no se modificaron. No se usaron imágenes generadas por IA.

## Resultados estáticos completos para los formatos examinados

| Elemento | JP | A09H | Resultado |
|---|---:|---:|---|
| Archivos del directorio ISO | 47 | 47 | nombres idénticos; límites, tamaños de volumen, endian y extensiones sin errores detectados |
| Miembros de contenedores START y NISPACK | 1165 | 1165 | mismo inventario y orden |
| LZS descomprimidos | 615 | 615 | 0 errores |
| PNG externos verificados | 6 | 6 | 0 errores |
| PMF (8 MOV y 1 ICON1) | 9 | 9 | todos decodifican desde inicio; tamaños PSMF y sectores MPEG comprobados |
| Archivos script (incluido script00) | 18 | 18 | todos idénticos byte a byte; 9499 registros; tablas de offsets válidas |
| Archivos talk (incluido talk00) | 18 | 18 | 16136 registros; conteos, metadatos no-offset y rangos conservados; offsets recalculados por traducción |
| TXP de nivel superior y miembros directos | 240 | 240 | mismos nombres, tamaños, campos de dimensión/paleta y cabeceras; 34 contenidos modificados |

19 archivos principales difieren en hash de JP, cambios esperados en una candidata localizada; esto no atribuye automáticamente todos los cambios a correcciones aprobadas. Los nueve PMF mantienen PTS/duración por paquete respecto a JP, y todos decodifican secuencialmente con FFmpeg. MOV01 y MOV06 tienen un aviso de DTS no monótono idéntico en original y A09H. MOV00 muestra 278 → 66 fotogramas clave, sin cambio de PTS/duración; es un indicio por investigar para los saltos intermitentes, no una causa probada. La revisión TXP no cubre todos los atlas embebidos en ANM ni prueba visualmente cada paleta. El control de scripts y tablas verifica estructura, no semántica de cada comando.

## Pruebas dinámicas realizadas

| Transición | A09H | JP control |
|---|---|---|
| Logo/advertencias → MOV00 | visible | visible |
| MOV00 interrumpido con START → título | llega al menú, sin destellos observados | llega al menú, sin destellos observados |
| Título → opciones | visible y funcional | visible y funcional |
| Opciones: derecha/izquierda → retorno al título | observado | observado |
| Empezar → carga | muestra Cargando... | carga |
| Carga → fondo del prólogo | observado | observado |
| Secuencias de narración, incluida salida del texto (fundidos) | observado | observado |
| Narración del mundo demoniaco → nueva escena del pueblo | Aldea de Holt, visible | mismo fondo del pueblo, visible |

El salto a título se realizó aproximadamente al fotograma de presentación 900 en A09H y 1380 en JP; no se comparan como si fuesen el mismo fotograma del vídeo. Las secuencias narrativas avanzaron mediante reproducción y pulsaciones de confirmación. No se terminó el capítulo, no se jugó una batalla ni se validó todo el juego.

### Captura e I/O

| Métrica | A09H | JP |
|---|---:|---:|
| Lecturas de ISO registradas | 419 | 588 |
| Archivos distintos identificados por extent | 16 | 16 |
| Cambios de archivo observado (lecturas consecutivas mapeadas) | 29 | 30 |
| Lecturas cortas o fuera del padding del sector | 0 | 0 |
| Fotogramas PPM capturados | 1005 | 793 |
| Ventanas de 3 fotogramas consecutivos analizadas | 955 | 739 |
| Candidatos de destello blanco aislado de un fotograma, según umbrales | 0 | 0 |

Los números de lecturas no son necesariamente iguales porque se saltó MOV00 en distintos momentos y existen cachés. Se interceptaron lecturas reales pread64/read/fread, se asociaron a los extents ISO, y se permiten únicamente las extensiones hacia el padding del mismo sector. No se descartan transiciones de recursos dentro de un archivo ya en memoria. Se registraron lecturas de SCRIPTPACK.DAT, START_JP.LZS, START_VM_JP.LZS, START_VM2_JP.LZS, MAPPACK.DAT, ANMPACK.DAT, TXPPACK.DAT y SOUND_01_JP.DAT entre otras. No hubo lectura corta ni fuera de los límites sectoriales para archivos mapeados.

El detector busca pequeños componentes muy brillantes que desaparecen en los dos fotogramas vecinos. También comprueba pantallas oscuras fuera de la zona del indicador de carga (después del logo). No es prueba universal contra puntos persistentes, de menor intensidad o durante intervalos no capturados. PPSSPP 2.0.1 y el backend real del usuario siguen sin probarse. Los blancos intermitentes permanecen como incidencia abierta.

### Evidencias privadas (huellas SHA-256)

- A09H opciones: `e8e92e2f4a04be70c64fa1e8050ad071b51e1cd3d22f1e64ff9451049342292b`
- A09H retorno al título: `502219618fd72cc838202bf1f8d49651a9b5fc8635851f914c1921fe071a44d0`
- A09H inicio del prólogo: `4b0ecdedfc887efb4774955861e5676a5a91863ef10eeb6fded1fbc94abf7421`
- A09H narración final: `281a71cda54daea6647bc36f14ec0d8101e33e0c5cbc89db9fe09f048ab41acd`
- A09H pueblo: `639044f5c428ed1e4520edcd6eea6ce69a783aef7dedca9eb7f9c9afc962d25d`
- JP pueblo: `188b987f50ec751d9134bf43d39d73d476b7c36078892aabdd4405b1e9d8101fb`

## Protocolo de regresión para cada candidata acumulativa posterior

1. Comprobar directorio ISO, extents, archivos reubicados, compresión, miembros, índices de script/talk, formato de TXP y decodificación de todos los PMF de principio a fin.
2. Registrar versión del emulador, backend, resolución, SHA de ISO y delta y estado de guardado; ensayar siempre A09H/candidata y JP original con idénticas condiciones y controles.
3. Interrumpir cada PMF al principio, mitad y final mediante START y el botón utilizado por el usuario; repetir varias veces, alternar reproducción completa y salto, examinar fundidos, negro, carga y primer fotograma estable. Capturar todos los fotogramas de las transiciones y observar en particular puntos blancos, pantalla residual, congelación y audio desincronizado.
4. Recorrer todos los cambios de pantalla: título/opciones/continuar/nueva partida, ventana de guardado y regreso, mapas y submenús, tienda/estado/habilidades, inicio de combate, efectos, recompensa y retorno, escenas naturales y omitidas. Comparar los cuadros y comprobar consistencia de fuente/paleta y restos del cuadro anterior.
5. Revisar cada salto entre archivos de secuencias y entre archivos de capítulo, incluidos límites Talk/Script, cambios de mapa, eventos de Adell/Axel y DLC/START_JP. Registrar identificador de capítulo/evento, recurso, paso exacto y evidencia; solo marcar casos efectivamente recorridos.
6. Si falla también JP, clasificarlo como probable problema del emulador/ajustes; si solo falla la candidata, aislar recurso/llamada/estado de búfer mediante candidato diagnóstico. No sustituir gráficos o vídeos aprobados por el original como corrección sin confirmar la causa. No publicar un nuevo parche acumulativo como corregido hasta repetir el caso fallido.

**Pendiente**: ensayos intermitentes de los 8 vídeos de historia en el motor (las nueve decodificaciones estáticas no los sustituye), entradas/salidas de todos los menús internos, capítulos completos, combates, guardado/carga y 18 DLC, PPSSPP v2.0.1 y Vulkan/OpenGL en dispositivo del usuario. No se certifica cobertura total.

## Herramientas reproducibles

- `transition_audit.py original.iso candidata.iso salida.json` (Python 3, Pillow, FFmpeg/FFprobe): verifica ISO, archivos, tablas de secuencias y texturas, y decodifica PMF.
- `gcc -shared -fPIC -O2 -o qa_hook.so ppsspp_qa_hook.c -ldl`: instrumento para PPSSPP SDL Linux OpenGL, mediante LD_PRELOAD. Definir QA_DIR con un directorio de capturas existente, QA_ISO con ruta absoluta a ISO y QA_TRACE con destino TSV. En QA_DIR/key escribir scancode SDL y duración aproximada en ms; en QA_DIR/shot escribir etiqueta de captura. Registra cada 60 frames y durante 75 frames tras cada entrada. No modifica la ISO. En la prueba se usó SDL_VIDEODRIVER=offscreen y SDL_AUDIODRIVER=dummy.
- Colocar directorios A09H/frames y JP/frames bajo una raíz QA, con io.tsv en cada directorio (QA_TRACE). `audit_frames.py --root ruta_QA` (Pillow, numpy, scipy) busca candidatos visuales; `trace_audit.py salida.json ruta_QA trace_report.json` mapea lecturas. Ajustar esta herramienta antes de usar otra pareja de etiquetas.

Toda la auditoría se realizó sobre archivos aportados por el usuario. No se publican ISO, DLC, estado de guardado o imágenes originales. Los informes y scripts son de diagnóstico.
