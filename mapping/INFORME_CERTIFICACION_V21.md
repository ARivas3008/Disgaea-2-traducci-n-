# V21 — Certificación de interlocutores y activación

Fecha: 2026-12-03. Fuentes inalteradas: guion JP blob 432745937bc609b6cb23f56b2adc2e2eda58ac2f; V12 blob 6963f71f995f9180c6c5d6ab6672159a416ec49b; ISO japonesa y cinco revisiones DLC.

## Interlocutores
1038 filas con ID ROSTRO/NOMBRE fuera de ETIQUETA_PREVIA: 1026 anclas únicas, contrastadas mediante huella agregada FNV-1a64 1cc58d76ba5ff114 y huella fuente 67142f5a9f960905; 12 restantes resueltas por continuaciones, siguiente interlocutor o secuencia (dos filas abarcan grupos de cabeceras). Resultado: 1038/1038 con selector localizado; 511 corroboraciones de nombre/rol (507+4); 527 identidades editoriales pendientes de corroboración. FNV no es criptográfico.
- 13 IDENTIDAD_BINARIA con ID explícito corroboradas dentro de esas 511.
- Otros 24 jueces base revalidados con cabecera y char.dat: 37/37 casos IDENTIDAD_BINARIA V12.
- 18/31 etiquetas previas de sistema corroboradas como mensajes sin retrato (05 FFFF); no prueba ausencia de voz.
- Los 48 jueces DLC V18 coinciden de nuevo con claves V12 y son distintos de las 1038 filas.
- 1080/1741 filas inspeccionadas en V21; otras 48 verificadas en V18; 613 restantes sin revisión individual en esos lotes. Los 173 casos gráfico-contextuales V20 siguen pendientes de certificación dinámica.

Tablas: SELECTORES_RESTANTES_V21.tsv (primera auditoría), RESOLUCION_12_V21.tsv (complemento obligatorio), JUECES_Y_PANTALLA_V21.tsv. No se modifica V12/V20.

## Activación
1704/1704 claves de bloque verificadas: 1584 base, 120 DLC; coincidencia de archivo, registro, evento y offset mediante 19 huellas agrupadas de la fuente.
679 con listas A/B; 1025 sin filtro local registrado, no necesariamente incondicionales.
497 indicadores distintos en listas A/B; 534 incluyendo parámetros candidatos 09/0A en los 1704 bloques (no es el universo completo V13).
219 candidatos al inicio, 164 al final: 374 de opcode 09 (334 con parámetro en B, 40 sin lista correspondiente, cero en A), 9 de 0A (ninguno en A/B). No se certifica polaridad.
458 grupos de variantes, 656 pares, 577 con indicadores opuestos (436 indicadores distintos); se incluyen variantes nativas externas al catálogo que comparten evento.
Nuevo índice script*.dat: 40687 registros, 9499 base y resto en cinco revisiones DLC; formato n, n offsets, n IDs, datos desde 4+8n. Último bloque puede incluir relleno.
243 candidatos 0C: 207 con destino en el mismo talk, 20 en script, 10 en ambos, 6 sin destino. 237 tienen al menos una referencia compatible. No se afirma todavía semántica de llamada ni salto.

## Prueba dinámica
Dos intentos de arranque PPSSPP bajo Xvfb: software y GLES con audio dummy. Fallan por SDL/PulseAudio, Vulkan sin dispositivo. No se llegó al juego; cero escenas nuevas verificadas dinámicamente.

## Evidencia local
Paquete Disgaea2_V21_certificacion_evidencias.zip, SHA256 6b862d4cb1a011ce4079306cf60f03eee76492d34f559e128867cab4359b8d7b; 27 archivos, incluyendo EVENTOS_1704_V21.tsv, INDICADORES_V21.tsv, VARIANTES_V21.tsv, SCRIPTS_INDEX_V21.tsv, REFERENCIAS_0C_V21.tsv, RELACION_09_0A_V21.tsv, COTEJO_FUENTE_V21.tsv, auditorías de interlocutores, código y logs. No se incluyen binarios originales. Las matrices completas de activación están en el ZIP local; en GitHub se publica el informe y las tres tablas de interlocutores.
