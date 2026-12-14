# Reutilización nativa de presentadores JP ← US (2026-12-14)

Estado BINARIO_AISLADO_OK para los atlas 23, 38, 394, 476, 510. No se requiere que el usuario redibuje nombres. No es aún integración acreditada en P14/P15.

Se reabrió el ZIP de 80 pares y ambas ISO originales. Inspección visual de los 160 PNG; identificación de los rótulos US Usagi, Pleinair y Axel. Se cotejaron las 18 ocurrencias de lote04/OCURRENCIAS.tsv directamente en ANMPACK.DAT, miembro/bloque/plano, dimensiones, hashes de índices y CLUT de índice 1 (paleta que presenta la mesa y los rótulos con colores coherentes; no se certifica selección en todos los fotogramas). El ZIP muestra la paleta 0 candidata, que también se identificó en la fuente.

| Atlas | Ficha | Texto | JP dimensiones | US dimensiones | Copias | Bytes cambiados por copia |
|---|---|---|---|---|---:|---:|
| 23 | p023 | Usagi / Pleinair | 512×128 | 512×128 | 8 | 2070 |
| 38 | p026 | Usagi / Pleinair | 512×256 | 512×256 | 5 | 2070 |
| 394 | p042 | Axel / Pleinair | 512×128 | 512×128 | 3 | 2151 |
| 476 | p046 | Pleinair | 640×128 | 512×128 | 1 | 2202 |
| 510 | p050 | Axel / Pleinair | 640×128 | 512×128 | 1 | 3312 |

Método: transferencia directa de los rectángulos de letras oficiales US, cuantización por distancia RGB al CLUT JP de índice 1, preservando alfa de cada píxel con esa paleta y el índice original si su RGBA ya coincide. No se sustituyó el atlas ni se redibujó ninguna letra. Para 476/510 se reconstruyó la porción de placa que US almacena a partir de y+70 en x=0, tanto en x=512 de la franja superior JP como en la copia inferior. En todos los planos, cero índices alterados fuera de los rectángulos, dimensiones, swizzle, CLUT y resto del miembro intactos. Las otras combinaciones de paleta y los fotogramas del juego quedan por validar. Decisiones técnicas: rectángulos y elección de CLUT 1 para cuantización.

Prueba de reinserción real en ISO JP de control con atlas 22,142,37: entrada SHA-256 54b6919c3b43aa47d369b8931bf2359bdea346cd1ca4e34e034dddcc3f4ce2ca; salida SHA-256 8eaac0257f95aa82fd840a32df4f1084c1fa66b9a91e6ff421338f6f6d0856e8, 854360064 bytes. Comparación integral byte por byte: 38877 diferencias, todas dentro de los 18 planos; cero cambios fuera de ellos. Los tres atlas anteriores quedan intactos. El manifiesto guarda los índices de reemplazo comprimidos (no un XOR; la preimagen se recupera de la ISO JP original), rectángulos y hashes originales/destino. Se comprobó localmente la reconstrucción exacta de los cinco planos desde el payload; SHA-256 del zlib 42e734fde644383dd6f467b9fc13db931afa1b14f5fe2e88f58f8aef807afc82 y blob Git 320ad7654f33d03d09f35e9310f3b166c7fe531d verificados. stage_layer.py es implementación de staging, pendiente de ejecución de la copia publicada y de prueba con instalador acumulativo.

No se publica ISO o ilustraciones completas, no se usa IA generativa. P14/P15 completo no disponible; falta ejecución PPSSPP y comprobación de copias adicionales, si existen.
