# RC13D-P15 — Correcciones parciales de las 13 incidencias del usuario (2026-12-14)

Estado: fuente experimental, no integrada, no ISO ni EXE nuevo. Base obligatoria P14 ISO SHA-256 ab782b4acfaf7070f088848fe0f379c0238de2b7741cb2eaa22a0b1989904813 y EBOOT 766760f8b445656f5e7f5e25f28b49717f43bbdba44175072d748b4a13a2158f. No volver a una base anterior. P14 permanece intacta.

## Correcciones de código preparadas
review26.go: 14 IDs de InProgramTxtDB.dat, registro 0 de music.dat y tres campos de oficio (Sean interno/externo, Tempei interno). Verificación de preimagen por ID, identidad y capacidad; referencia de banco solo con checksum FNV y límite de filas. Conserva las otras 1091 entradas y los campos vecinos. La función BuildReview26 solo genera recursos de desarrollo en memoria tras verificar SHA de la ISO y ELF P14; no escribe ISO, no cambia EBOOT ni activa fase en el instalador. No hay hashes de salida real todavía. No aplica al DLC: falta comprobar variantes y reconstruirlas.

Fuentes de IDs: translation/es/system/v90/SISTEMA_ES_V90_P06_C.tsv, SISTEMA_ES_V90_P05_A1.tsv, patcher/rc12t/menus/labels.json y QA_RC13B/QA_P06/P12/P13/P14. Las preimágenes editoriales son hipótesis a comprobar contra P14; si difieren, se aborta. No sustituir marcadores por búsqueda global. No se declara corrección visual.

## Inventario y criterios de aceptación
| ID | Captura / problema | Trabajo de código y aceptación pendiente |
|---|---|---|
| 01 | Aviso de objeto (194845/194849) | IDs 40 y 226, segunda fila «¡Ya lo tienes!». No equiparar ramen y bebida: son objetos diferentes en capturas no sincronizadas. Verificar icono, nombre del mismo objeto, ancho y márgenes reales. |
| 02 | Combo y alcance (194925/194931) | ID175 «□Ver alcance»; nativo: separar aviso de combo (780/781) y ayuda derecha, conservar signo y porcentaje. |
| 03 | Precisión y triángulo (194945) | ID788 «Acierto», separar icono de la etiqueta; no alterar lógica de entrada. |
| 04 | Reinicio y cabeceras de tiendas (194958/195003) | IDs814–817, 871; abreviaciones no sustituyen ajuste dinámico del cuadro. Medir máxima fila y limitar rectángulo al viewport 480×272; centrado y margen. Auditar todos los NPC que usan el mismo constructor. |
| 05 | Rozy, título recortado (195018) | char.dat IDs 1/23; el límite nativo de copia de 19 bytes documentado en P06 exige recuperar la frase completa «Hija del rey demonio» en la composición de encabezado, sin ampliar estructura de guardado. Pendiente. |
| 06 | Reproductor de música (195031) | music.dat 0 «Al azar», ID941 «Música del M. Obj.» provisional. Falta comprobar separación de columnas, iconos y canciones largas. |
| 07 | Ayuda tienda música (195042) | ID933 abreviado sin cambiar significado. Medir FontB real y ajustar si todavía no cabe. |
| 08 | Registros páginas 3/4 (195059/195105) | ID1015 «Derrotados». Reposicionar contador completo dentro de panel, sin perder denominador. Probar valores máximos. |
| 09 | Registros página 1 (195116) | Pendiente: columna de números con anclaje derecho fijo, reservando ancho para magnitudes máximas y tiempo. |
| 10 | Registros página 2 (195127) | IDs1010/1011 acortados por contexto; alinear cifras y unidad «pisos» sin solapamiento. |
| 11 | Enciclopedia de armas (195142) | IDs974/977. Mantener etiquetas completas y ampliar menú hacia izquierda sin salir de pantalla ni invadir otro panel. Pendiente. |
| 12 | Puntos suspensivos (195158) | Glifo de elipsis japonesa/alias de FontB: comprobar código real y línea base; edición nativa de glifo o mapeo a tres puntos ASCII según consumidor. No sustituir el signo globalmente ni mover otros glifos. Pendiente. |
| 13 | Género de NPC (195211/195220) | Sean «Cartera»; Tempei «Vendedora musical» provisional para caber en copia de 19 bytes. Forma final «Vendedora de música» requiere verificación del compositor de oficio. Revisar otras identidades antes de modificar sus géneros. |

## QA ejecutado
TestReview26 PASS local, con fixtures sintéticos y stubs de E/S no ejecutados: tabla 1105 IDs (14 sustituciones, 1091 intactos), CHAR interno/externo, music.dat sin alterar descripción, resolución de fila y tres rechazos (checksum, preimagen, referencia fuera de rango). No se ejecutó BuildReview26 con ISO real ni el instalador completo, ni PPSSPP. No afirmar que el código de MIPS o los 18 DLC han sido probados.

## Bloqueo de recuperación
El árbol de P14 conserva el motor y planes textuales, pero no contiene system13_plan.json.gz, bank14_plan.json.gz ni los restantes deltas privados acumulativos. El informe P14 declara que el respaldo binario permaneció local. No hay release ni artefacto P14 en GitHub; no se localizó el respaldo ni EXE P14 en archivos disponibles. Recuperar RC13D_P14_Respaldo_Acumulativo.zip, SHA-256 3765f753bac5cfe936adea4f5fe83bc3c12a254cbb9f8f5e3b1dd0ee901332c8, 35502499 bytes. El archivo japonés original no reemplaza este respaldo. Con él reconstruir P14 desde cero, validar ambas SHA, identificar consumidores MIPS exactos, medir FontB, integrar las variantes DLC y ejecutar todas las regresiones de P14 (paginación, sonido y cambio de personaje). No distribuir parche incremental ni activar cambios sin verificación.

runtime_certified=false; patch_applied=false; release_allowed=false.
