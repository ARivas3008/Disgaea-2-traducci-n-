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

## Actualización 2026-12-06 — Prueba dinámica ejecutada
El kernel Python permitió recuperar los originales y arrancar PPSSPP 1.20.4 en Xvfb 960x544. ISO original SHA256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. Se verificaron los tres hashes históricos V91. Se midieron 118 alias (20 con margen crudo positivo); se dibujaron muestras con l/i/I, j/r/t/f/L, í/Í/ì/¡/!, y la frase aprobada del ritual. No es certificación visual de todos los alias.
- Variante privada: l F071, i F06E, I F089; glifos clonados 2532/2533/2534 en celdas vacías sin referencias; desplazamiento de tinta 2 px izquierda y reducción de avance 2 px. FTD l/I 0902→0B00, i 0A02→0C00. No cambia forma ni tamaño.
- ala en captura 2×: columnas oscuras antes [90,99],[110,111],[118,127]; después [90,99],[106,107],[114,123]. Hueco anterior 10→6 px de captura (5→3 nativo equivalente), posterior 6→6 (3→3). aIa: mismos huecos antes y después de la corrección. Umbral RGB máximo <100. Se observaron muestras de i corregida; no se certifican todas las combinaciones.
- Restauración exacta de FNT, FTD, textura, búfer y hook. Control JP: 15360 píxeles de región textual, cero diferencias. Log sin coincidencias Bad memory access o Bad Execution Address, cobertura limitada. Audio dummy.
- Código reproducible bearing_variant.py, commit 0aea61f10d318a18e85d26532a49d48481c604d2. Función apply ejecutada localmente y tres hashes de salida exactos. No se integra todavía en el compilador acumulativo.
- Evidencias entregadas por chat: Disgaea2_QA_V94_espaciado_glifos.zip (3979605 bytes, SHA256 354cf7935788e26fe019bbdb5933c1e3ac1c3aa6196b27b3511a4984898826e0, CRC correcto). Capturas no publicadas como binarios en GitHub.
  - 02_antes.png 8d3447972e20fecfa47e34bedadca38b7a6c79f3d370c9d072a160e59d6070fd
  - 03_despues.png f2735ec591124b4a1280467021a193826b30b65736e688912f59656abf0529c5
  - 05_frase_antes.png e3e771df2e89ecadbf8045cfa9b6f796a516537a55dc4f9f029ffa88d9f56e37
  - 06_frase_despues.png b293a478f5e8d70620f4bb45e53570dc7c1d3f4ae9935e67f04d6303df4d2b25
  - comparativa_real.png 56d21a333bc4abb4ce56bfd20a4260e00b76bef8eb1b11140712ccd0f23795b9
QA-011: corrección experimental confirmada en muestra l e I; i probada visualmente. Resto de caracteres con margen positivo requiere evaluación individual. QA-009/010 sin cambios (capacidad de fila y tercera línea). No parche permanente, no ISO acumulativa, no cambios main.
