# QA-011 — Espaciado izquierdo de la l minúscula
Observación del usuario: el hueco anterior a la l es demasiado grande; el posterior parece correcto. No confundir con el origen X del cuadro. QA-009 (capacidad de fila y ancho desaprovechado) sigue siendo independiente.
## Inspección de fuentes
- RC03 copia el identificador FNT y la métrica FTD de cada ASCII a su alias privado; l (ASCII 6C) corresponde al alias F071, índice 0x23D1. El hook histórico cambia el avance del cursor, no está demostrado que normalice el origen de tinta. El byte bajo FTD requiere trazado de la rutina de dibujo 088A7ED8; no se presupone que sea un bearing con signo.
- Se descomprimió el flujo zlib de font_recipe.json directamente en un intérprete JS, se verificaron 4116 bytes y Adler32 2e1e0854, y se midió la ocupación no nula de cada celda 14×14 (42/42).
- Margen izquierdo crudo: 35 glifos a 0 px; º y — a 1 px; í, Í, ì, ¡ y · a 2 px. Ninguno tiene anchura de tinta mayor que el avance modelado 15-high. Esto no prueba separaciones visuales correctas ni semántica del byte bajo.
- La l no está entre los 42 glifos personalizados; no se dispone de la textura ASCII en el JSON. No se ha medido su margen real ni el del resto de ASCII.
## Plan verificable
1. Auditar el START decodificado exacto con audit_glyph_bearings.py (nuevo código en rama native-recovery). Lee atlas, FNT, FTD, registra aliases, anchura y bordes de tinta; no modifica archivos. El flujo de receta se comprobó de manera independiente en JS, la CLI Python completa no fue ejecutada.
2. Capturar en motor cada alias disponible al inicio y en pares; priorizar l, L, i, I, j, t, f, r y signos. Muestras: ala/ele/olo, al/la, ll, ila/ali, él, ella, palabras con espacios. Medir diferencia entre el cursor, origen de dibujo y los dos bordes de tinta, y distinguir hueco de glifo precedente.
3. Si se confirma un bearing excesivo, corregir solo alias privado (métrica y/o posición de tinta, sin modificar glifo compartido japonés). Conservar margen derecho observado: si se mueve la tinta a la izquierda por d píxeles, evaluar reducir también el avance d, siempre que el modelo y la captura confirmen ambos cambios. No fijar d arbitrariamente.
4. Medir pares antes/después, controles JP y texto completo; recalcular paginación tras consolidar métricas. Mantener capacidad de fila como problema independiente.
## Bloqueo actual
El entorno local devolvió ClientError en dos intentos y Python no ejecutó. No hay capturas nuevas, no se ejecutó PPSSPP ni se aplicó una corrección a l. No se cambia main, glosario, maestro ni hook existente.
