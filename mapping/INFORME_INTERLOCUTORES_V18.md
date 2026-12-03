# V18 — Verificación binaria de interlocutores (avance parcial)

## Resultados obtenidos
- 48/48 atribuciones de jueces DLC comprobadas: Toro (850, 24) y Kuro (860, 24).
- Se revisaron las cinco revisiones japonesas 00, 05, 09, 13 y 17: 240 verificaciones de registros y selectores, con SHA-256 idéntico por registro entre revisiones. Véase DLC_INTERLOCUTORES_V18.tsv.
- Se contrastaron 813 firmas de anclas nativas únicas de los archivos talk01, talk02, talk03, talk04, talk05 y talk20 con la tabla V12 y el guion JP: 662 coincidencias, de ellas 626 ETIQUETA_PREVIA, 25 IDENTIDAD_CORROBORADA y 11 IDENTIDAD_BINARIA ya existentes. Véase INTERLOCUTORES_ANCLAS_05_V18.tsv.
- De las 3977 etiquetas heredadas pendientes, 626 obtuvieron corroboración de ancla (15,74 %); 3351 aún no tienen esa corroboración en V18. No se equipara la coincidencia estática de retrato con certificación de identidad en ejecución.
- Barrido de 23 archivos (18 del juego base y cinco talk00 DLC), 25961 registros y 24913 cabeceras candidatas, con 19271 asociaciones de selector a nombre único en la tabla y 5642 sin resolución única. Las apariciones repetidas entre revisiones no son interlocuciones distintas.

## Hallazgos
En char.dat se distinguen dos campos LE de 16 bits en +76 y +78, relativos al inicio de cada registro de 246 bytes; se conservan ambas asociaciones como candidatos. El campo +78 permite recuperar retratos de personajes como papá (6002), mamá (6013) y director (6050). Algunos selectores se comparten entre personajes; no se les asigna identidad única automáticamente. Las cabeceras con 08 y las ramas con selecciones dinámicas requieren análisis adicional.

## Reproducibilidad y límites
El barrido se ejecutó sobre los archivos extraídos localmente de la ISO y las revisiones DLC. El cotejo publicado usa una firma de 64 bits (FNV-1a sobre puntos de código Unicode) de archivo, registro, evento, offset decimal, primera línea y nombre, unidos por NUL. Se excluyeron anclas repetidas por archivo/registro/primera línea; únicamente se normalizó el alias ロザリー a ロザリンド. El cotejo de 662 firmas se ejecutó en el conector GitHub sobre los archivos V12 y JP. No constituye una prueba criptográfica ni una verificación de ejecución. Las evidencias locales conservan los offsets, cabeceras, primera línea y SHA-256 de archivos y registros. No se modificó V12, la ISO ni el guion JP. El cotejo exhaustivo de las 5718 filas mediante la utilidad local requiere disponer del repositorio y de las evidencias en un mismo entorno; no se ha ejecutado todavía.

Estado: **en curso**, no 100 %.
