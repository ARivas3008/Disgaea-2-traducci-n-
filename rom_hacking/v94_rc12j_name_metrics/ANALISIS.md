# RC12J — métricas nativas de name.txp EN

RC12H y RC12I rechazados por el usuario. No integrar. Esta fase es análisis, no edición. Sin generación de imágenes ni fuente externa.

Se reabrieron los PNG indexados nativos RC12G y RC12I. Plano original EN 256×256 SHA-256 532d21373679a005c9d0bdb1b9e7ee61e57110217a4668123197e56114746ef2. 22 celdas ocupadas, 128×16. Estilo sans serif proporcional regular, no cursiva; Arial/Helvetica son analogías visuales, no identificación de la familia original. No se dispone de métricas vectoriales originales.

## Medidas reproducibles
Coordenadas locales por celda (origen superior izquierdo); x inicial inclusiva, final exclusiva. Núcleo claro índice >=12, transición y cuerpo índice >=10. Los cortes son ventanas de muestra, no garantizan separación independiente completa ni avance tipográfico.
| Letra | Celda 0-based | x | Núcleo ancho×alto | Núcleo y inclusivo |
|---|---:|---|---|---|
| A | 1 | 48:59 | 10×12 | 1–12 |
| D | 9 | 38:48 | 9×12 | 1–12 |
| E | 10 | 50:58 | 7×12 | 1–12 |
| H | 4 | 40:50 | 8×12 | 1–12 |
| M | 17 | 22:34 | 12×12 | 1–12 |
| P | 13 | 29:37 | 8×12 | 1–12 |
| R | 2 | 42:50 | 7×12 | 1–12 |
| T | 14 | 51:62 | 11×12 | 1–12 |
| Z | 19 | 75:83 | 8×12 | 1–12 |
| a | 4 | 50:57 | 6×8 | 5–12 |
| b | 15 | 59:67 | 7×12 | 1–12 |
| d | 7 | 69:77 | 7×11 | 2–12 |
| e | 17 | 57:64 | 7×8 | 5–12 |
| i | 9 | 49:51 | 1×12 | 1–12 |
| l | 11 | 80:83 | 1×12 | 1–12 |
| m | 6 | 69:82 | 12×8 | 5–12 |
| n | 19 | 108:115 | 6×8 | 5–12 |
| o | 4 | 81:89 | 7×8 | 5–12 |
| r | 13 | 69:74 | 3×8 | 5–12 |
| s | 17 | 42:49 | 6×8 | 5–12 |
| t | 10 | 58:63 | 5×10 | 3–12 |
| u | 16 | 87:95 | 6×8 | 5–12 |
| y | 13 | 92:100 | 7×9 | 5–13 |
| z | 2 | 59:66 | 6×8 | 5–12 |

Línea inferior del núcleo habitual y=12 (no métrica vectorial); transición hasta y=13; y llega a y=14 con índice >=10. Mayúsculas con transición generalmente 13 px de altura y minúsculas de cuerpo 9–10. No igualar anchos. Separación de cuerpos >=10 a veces cero columnas vacías; espacios entre palabras: Masked Man 6 columnas (73:79), Masked Woman 5 (61:66), Overlord Zenon 5 (70:75), Pvt. Prinny 5 (55:60). No imponer hueco fijo artificial ni usar bounding boxes como avances.

## Paleta medida
Índice RGB/alpha: 0 000000/0; 1 000008/12; 2 000008/42; 3 000008/68; 4 000008/96; 5 000008/129; 6 000008/159; 7 010101/219; 8 020202/191; 9 020202/255; 10 3B3B3B/251; 11 7B7B7B/255; 12 B2B2B2/255; 13 CCCCCC/255; 14 E1E1E1/255; 15 EFEFEF/255.
Corte horizontal real L en Laharl y6, x44..52: [0,5,14,11,7,2,0,0,0]. H en Hanako y3 x38..50: [0,1,10,14,10,6,1,0,1,10,14,10,8]. Núcleo frecuente de 1–2 píxeles; antialias asimétrico de fase subpíxel. Los índices de alpha no son monótonos (7 alpha219, 8 alpha191), no se pueden combinar con máximo de índice como regla general.

## Diagnóstico RC12I medido
Director EN: 346 píxeles >=10, 355 píxeles 1–9, proporción 1.026; Directora RC12I 396 y 528, proporción 1.333. En EN, índice 1=105, 8=32; RC12I 1=0, 8=268. Rozy RC12I: 219 cuerpo, 303 contorno; Mamá 269/401; Papá 221/330. Los rótulos nuevos pierden índices 1,4,6,9 por la función outline y concentran el contorno en 7/8. La comparación es entre textos diferentes; las distribuciones no equivalen a una medición aislada de grosor. No obstante, el perfil de sombra original no se preservó. RC12I también usa cortes fijos de glifo y avance ancho recortado+1: destruye parte de la fase y kerning nativos. p rotada de d, j/acento manual no validados. Rechazado visualmente por usuario.

## Siguiente criterio de edición
Conservar rótulos y fragmentos exactos incluyendo su antialias, separar donantes mediante inspección de cada píxel y elegir variantes según vecinos. Medir perfiles de asta y línea base, no reescalar ni engrosar. Reconstruir solo caracteres necesarios ausentes, comprobar con muestras nativas; sombra según perfiles originales (no dilatación uniforme ni máximo de índice). Ajustar avances y kerning con ejemplos EN. Auditar nombres a escala 1:1 y ampliación entera antes de remapeo; conservar texto JP→ES. No declarar identificación exacta de fuente ni aprobar nuevos assets. No se modificó atlas, motor o acumulativo en RC12J. release_allowed=false.
