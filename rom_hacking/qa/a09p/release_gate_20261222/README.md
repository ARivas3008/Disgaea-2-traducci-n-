# Control de cierre acumulativo: interfaz, localización y audio

Complementa la auditoría del 22/12/2026. No es una nueva ISO, xdelta, EDAT ni versión jugable. El código es un analizador original de trazas normalizadas; no abre, ejecuta o reconstruye recursos del juego. 

## Qué exige

- ISO: 47 miembros documentados en A09P (cualquier cambio de inventario debe investigarse), SHA-256 del artefacto final, e identificación de 18 EDAT.
- 11 familias de casos base: lista de Asamblea, ordenación, resultados, HUD, cartel de técnica, diálogo, idiomas, terminología, narración centrada, entrada de combate y salida de combate.
- Por cada EDAT: 6 familias (técnicas, paginación, idiomas, terminología y ambas transiciones sonoras). El hecho de que varios EDAT tengan el mismo hash no acredita la ejecución de cada ruta. 119 combinaciones mínimas; no equivalen a todas las escenas.
- Mismo hash de artefacto en cada evidencia, referencia original comparada, recorrido completo, hash de captura/traza privada.
- Valores medidos de recorte, colisión, caracteres recortados, números sin explicación, páginas evitables, controles discordantes, idiomas residuales o términos incoherentes según el caso. Las medidas deben ser reales; no confundir el cribado previo de 267 cadenas por longitud con 267 errores.
- Para audio, al menos tres recorridos independientes de cada dirección. Se requiere traza completa de instancias BGM (start/stop/gain) y hashes de bloques PCM decodificados de la grabación privada. Se distingue BGM de efectos y voces; una transición de ganancia de dos pistas solo es autorizable cuando está contrastada en la referencia. Nunca detener todos los canales para corregir un problema BGM.
- El doble inicio de una pista se registra aparte de la mezcla de pistas diferentes. Bloques PCM iguales, consecutivos, de igual duración y no silenciosos son candidatos de repetición, no prueba causal de fallo: pueden ser música periódica. Comparar la salida de referencia y las marcas temporales. No confundir los dos canales estéreo con dos instancias BGM.
- El informe editorial debe conservar 7.812 entradas del máster; las discrepancias pendientes de idioma, ancho y paginación deben estar resueltas e inspeccionadas. Toda evidencia de fallo de la versión evaluada bloquea su aprobación.

## Reproducción

```sh
node test_release_gate.mjs
node release_gate.mjs EVIDENCIA_A09P_PENDIENTE.json
```

Las pruebas sintéticas verifican detección de doble inicio, mezcla de canciones, transición autorizada, exceso de duración, independencia de efectos, falta de traza, repetición PCM y silencio, bloqueo por cobertura ausente, aceptación de un manifiesto sintético completo y rechazo si una colisión reaparece. Un manifiesto sintético nunca es evidencia del juego.

Resultado real del manifiesto A09P actualmente disponible: BLOCKED, 119 combinaciones exigidas, 0 con la nueva evidencia completa, 120 motivos (119 faltas de evidencia específica + auditoría editorial abierta). Los hashes son los documentados en ../QA_SYNC.json; no se reconstruyeron artefactos. Los ensayos históricos gráficos no contienen las mediciones y trazas de sonido necesarias. Esta cifra no dice que las 119 rutas estén rotas: dice que no se pueden certificar bajo el nuevo criterio.

## Formato mínimo de evidencia

`iso: {sha256,files}`, `dlc: [{id,sha256}]`, `editorial: {screenedRecords,unresolvedLanguage,unresolvedWidth,unresolvedPagination}`, `runs: [{scope,caseId,artifactSha256,evidenceSha256,status,runId,referenceCompared,fullPath,checks,bgm,pcmBlocks}]`. En `checks` suministrar los contadores pertinentes a cada caso (ver script). Los tiempos son milisegundos, la ganancia es 0..1. No publicar capturas, canciones, datos de juego ni partidas privadas. El analizador comprueba coherencia del manifiesto suministrado, no su autenticidad ni una ejecución real.

La incidencia de sonido permanece abierta: el usuario informa duplicación en entrada/salida de combate, pero aún no se dispone de grabación ni traza con marcas de canales. No se atribuye sin pruebas a un fallo de buffers de audio ni de GE. No se publica una versión jugable corregida con base en resultados sintéticos.
