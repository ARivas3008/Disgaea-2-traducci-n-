# A09AT — paginación TALK uniforme (experimental)

Base acumulativa A09AS, commit 6e441403f9dad41fb8c7a9774393e8bb00ec8528; no cambio editorial. No aprobar hasta la prueba visual de conversaciones.

## Regla
- Diálogo ordinario elegible: 340 px medidos según la ruta real (FontB directa o ancho/kerning del banco), 101 bytes codificados incluido NUL, hasta tres filas por página. Llenado por palabras; todas las páginas intermedias tienen tres filas dentro del mismo bloque narrativo; las filas finales pueden ser más cortas.
- No cruzar barreras de control, metadatos, pausas explícitas, opciones, filas vacías o campos de sustitución dinámica; los bloques protegidos quedan byte-exactos, no constituyen certificación de su diseño visual. Si se necesita reflow de estos últimos, medir la expansión efectiva en la ruta original y validar cada control.
- Separar cada fila con su terminador, preservar marcadores de página y barreras, comparar la secuencia de palabras y signos de cada bloque antes/después. No convertir páginas completas en una cadena ni crear referencias a vecinos.
- Conservar F0 inline para Asamblea Oscura; banco A09AO para filas habituales, 128 bytes por entrada, etiqueta de identidad en +124, NUL acotado y fail-closed, no alterar filas existentes. Agregar entradas al final de EBOOT, actualizar contador, longitud de directorio ISO y tamaño del volumen. No modificar otra lógica de ejecución.
- LZS sin coincidencias superpuestas (longitud <= distancia); no publicar ISO, textos, ni recursos extraídos.
- Otros miembros y recursos idénticos a A09AS, incluidos gráficos, vídeo, audio y archivos no TALK.

## QA
- 18 tablas ISO, 16 136 registros físicos, 18 164 bloques de prosa elegibles; 10 256 modificados en 6 715 registros. 56 115 -> 52 918 filas y 26 035 -> 25 166 páginas (solo bloques elegibles).
- Dos variantes TALK en 18 EDAT: 3 968 bloques de prosa elegibles, 1 762 modificados en 794 registros; 8 914 -> 8 608 filas; 4 468 -> 4 400 páginas. Contabilización por variante única, no multiplicada por EDAT.
- Banco de 10 640 a 16 733 filas, 6 093 nuevas; banco preexistente intacto. Única modificación de código residente: límite de índice en 0x1897ec. START ISO 4 988 230 -> 4 987 126, dentro de capacidad 5 013 504.
- VCDIFF reconstruido directamente desde JP auténtica y comparado con A09AS más overlays exactos. Lectura independiente de todas las tablas, registros, límites, texto y controles; ZIP CRC y hashes de los 18 EDAT.
- PPSSPP 1.20.4 Linux: arranque y pantalla de título correctos, START completo coincide byte por byte en RAM. 5/5 START únicos DLC en cargador nativo mediante ISO privadas de diagnóstico; no se activaron eventos DLC.
- **Pendiente:** conversaciones visuales de juego, uso efectivo de nuevos índices en RAM, casos con variables/opciones protegidos, activación de DLC y Android. No se afirma resuelto el problema anterior de vídeos publicitarios. Sin cambios lingüísticos.

## Recuperación autorizada
Aplicar xdelta sobre JP ULJS00183 original, no sobre A09AS. Sustituir juntos los 18 EDAT. Cargar partida normal, no savestate.
- JP SHA-256: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55
- A09AS ISO: 82d327679a029e3526b8364493a38d8ef22fe438a287768666ee51471dad2006
- A09AS xdelta: 9b9835fe08bda5206721ae9094c9788656c1c38bc5982f10a99bc87c909bc641
- A09AS DLC: def3342d6075779f27ada5ab2c16d14e81de71f2f09a28db0d6755686b5612e5
- [A09AT xdelta en Drive del usuario](https://drive.google.com/file/d/1iOIf-XsE2bnBUMKuExBK6bimoUvU0bph/view), 89987808 bytes, SHA-256 8328ffc85ba52788fe8d388cf1f2b42f67a6317ccb86549f746b18d2dfc1580c.
- [A09AT 18 EDAT ZIP en Drive del usuario](https://drive.google.com/file/d/1Dz1alZT_vVqRsvPnWPP3f_xqWJyC34VM/view), 68472489 bytes, SHA-256 db5b13c51acfe8366f6b939ff49f8b0e5f15f5edc7d590af1ddf84b1a2400c20.
- ISO resultante: 864940032 bytes, SHA-256 4d74063db416cadc97a331b832759604054f6c322842a861f12cd4488b0c7bb4.
Drive confirmó hashes de ambos artefactos. Library no pudo guardarlos por límite de almacenamiento. No publicar ISO ni EDAT de origen.

## Reconstrucción
Copiar fuentes de esta carpeta a un directorio privado, colocar originales autenticados bajo JP.iso, A09AS.xdelta y A09AS_DLC.zip. Linux/Python 3 y g++.
```
python prepare_a09at.py
python build_a09at.py
python verify_a09at.py
```
El generador publicado fija las fechas ZIP de la entrega y los niveles de compresión; se verificó aparte la recreación exacta del ZIP desde los 18 miembros producidos. La preparación y la reconstrucción completa desde esta carpeta no se reejecutaron después de documentar el empaquetado. El QA original corresponde al binario entregado.
Para reproducir el diagnóstico nativo: PPSSPP AppImage 1.20.4 extraído bajo emulator/squashfs-root; compilar el hook local con gcc -shared -fPIC -O2 a09an_qa_hook.c -ldl -o runtime/qa_hook.so; chmod +x runtime/launch.sh; instalar Pillow; ejecutar runtime_flow.py y verify_dlc_a09at.py. Los diagnósticos no forman parte del parche. QA_SUMMARY.json excluye únicamente la lista extensa de índices físicos modificados; el generador emite el QA completo.
