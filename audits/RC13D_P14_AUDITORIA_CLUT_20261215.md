# P14 — Auditoría de paletas nativas JP/US (2026-12-15)

## Alcance y resultados

Se abrieron las dos ISO originales aportadas, verificando SHA-256 JP afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55 y US f1ca5053689ac2b3a9c9cd44812161123cf0e42e4217a03fcb6439c1c0695028. Se leyó INDICE.tsv del ZIP del catálogo. Se recuperaron los TXP de START_JP/US.LZS, START_VM_JP/US.LZS y TXPPACK.DAT, los planos ANM de ANMPACK.DAT (incluidas entradas LZS) y START/anm0000.dat. Para US, las fichas 59/60 (atlas 846/847) se localizaron en bloques 50/51 en lugar de JP 69/70. Coincidencia 160/160 hashes de recursos (38 TXP y 122 planos ANM), PNG y RGBA del catálogo. Todas las 160 vistas del catálogo coinciden visualmente píxel a píxel (normalizando RGB oculto cuando alpha=0) con un banco nativo.

La cabecera TXP de START contiene cantidad de bancos y flag de swizzle, no solo entradas de un banco: sys2 JP 16/US 4, number JP 16/US 5, state2 e item 16/16. Los bancos se recuperaron de los bytes originales, desentrelazando índices cuando corresponde. En ANM se extraen las tablas CLUT y sus subbancos; se comparan con los últimos campos de rectángulos y el banco candidato de flag&255 para 4bpp. Esta interpretación es una hipótesis estructural, especialmente cuando los límites de rectángulos exceden las dimensiones aparentes. No se afirma que el motor utilice una sola paleta por atlas o que toda referencia cruda sea semánticamente correcta.

Se examinaron las vistas principales y las variantes de los recursos sospechosos. 18 fichas con alternativa recomendada; 13 fichas adicionales con variantes a conservar, y 49 sin defecto de referencia identificado en esta revisión. Los créditos 313–334 mantienen su vista de referencia, aunque tengan bancos adicionales. Las recomendaciones son para facilitar edición, no para reemplazar globalmente la CLUT del juego.

## Referencias mejoradas

Notación tabla:banco, desde cero. Las mismas recomendaciones existen en ambas ediciones.

| Página | Recurso | Catálogo | Recomendación | Motivo |
|---|---|---|---|---|
| 6 | state2.txp | 0:0 | 0:6 | COLOR CHAIN y cifras en escala de grises, sin artefactos; conservar banco 0 para atributos. |
| 7 | item.txp | 0:0 | 0:2 | BONUS/SUN legibles; conservar banco 0 para iconos. |
| 23 | Atlas 23 | 0:0 | 1:0 | Mesa y placas; referencia cruda 0 y 1. |
| 24 | Atlas 24 | 0:0 | 2:0 | Titular; referencia cruda 2. |
| 26 | Atlas 38 | 0:0 | 1:0 | Mesa y placas; referencia cruda 0 y 1. |
| 27 | Atlas 39 | 0:0 | 3:0 | Titular; referencia cruda 3. |
| 30 | Atlas 144 | 0:0 | 3:0 y 4:0 | Dos titulares; exportar vistas separadas. |
| 31 | Atlas 171 | 0:0 | 3:0 | Titular; referencia cruda 3. |
| 39 | Atlas 360 | 0:0 | 3:0 | Titular; referencia cruda 3. |
| 40 | Atlas 385 | 0:0 | 0:2 | Claqueta legible; otras zonas referencian bancos 1,5,10. |
| 42 | Atlas 394 | 0:0 | 1:0 | Mesa y placas; referencia cruda 0 y 1. |
| 46 | Atlas 476 | 0:0 | 1:0 | Mesa y placas; referencia cruda 0 y 1. |
| 47 | Atlas 477 | 0:0 | 2:0 | Titular; referencia cruda 2. |
| 48 | Atlas 479 | 0:0 | 2:0 | Titular; referencia cruda 2. |
| 49 | Atlas 507 | 0:0 | 3:0 | Titular; referencia cruda 3. |
| 50 | Atlas 510 | 0:0 | 1:0 | Mesa y placas; referencia cruda 0 y 1. |
| 52 | Atlas 523 | 0:0 | 2:0 | Colores naturales, referencia cruda 2 y coherencia visual JP/US. |
| 53 | Atlas 524 | 0:0 | 3:0 y 4:0 | Dos titulares; exportar vistas separadas. |

Variantes adicionales a preservar: p003 sys2 (0–3), p005 number (0–4), Atlas 88, 213, 239 (ya tabla 3), 248, 297 (FIRE!/LOCK ON, bancos 9/10 además de sprites), 470 (ya tabla 2), 518 (asamblea, distintos colores), 552, 584 (tablas 0/1), 846 (iconos y estados), 847 (cofres). No cambiar los bancos globalmente. El resto de las 80 fichas conserva su vista inicial en el nuevo catálogo.

## Entrega local

Disgaea2_P14_Paletas_Nativas_Revisadas.zip: 23.304.874 bytes, SHA-256 69a02ca8130f7bd7631b75aa62c8e40af1a973ede9490c6b60734975667bbd1d, ZIP íntegro (testzip sin errores).
- RECOMENDADAS: 164 PNG (dos vistas adicionales por edición para las fichas 30 y 53, sobre 160 imágenes).
- VARIANTES: 647 PNG distintos visibles por ficha/edición; deduplicación por RGBA normalizado, sin descartar las referencias a bancos duplicados y transparentes.
- AUDITORIA_160.tsv: 160 registros.
- BANCOS_CLUT.tsv: 1276 ocurrencias de bancos (no bancos únicos globales), SHA de CLUT y RGBA, visibilidad, referencias crudas y ruta de PNG.
- REFERENCIA_POR_ZONAS: cuatro vistas mixtas solo para edición. state2 sustituye la zona [256:512,174:256] visualmente por banco 6 e item [0:184,96:128] por banco 2. Estas zonas son decisiones de presentación, no coordenadas de ejecución certificadas. No importar como si fueran una paleta global.

No se publican imágenes del juego ni ISO en GitHub. No se cambió un byte de las ISO, índices ni paletas originales. No se alteraron las texturas españolas aprobadas ni las capas anteriores. La CLUT nativa de state2 ya está localizada; la edición española de CADENA DE COLOR continúa pendiente. El uso real por fotograma/escena queda pendiente de validación PPSSPP. Sin IA generativa.
