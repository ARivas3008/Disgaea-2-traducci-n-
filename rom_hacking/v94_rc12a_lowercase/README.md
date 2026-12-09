# RC12A — Búsqueda de minúsculas donantes
Auditoría de solo lectura de las ISO JP y US. Sin modificación de script, fuente de diálogos, ISO o parcheador.

## Alcance ejecutado
ANMPACK, SHORTANIMEPACK, CUTINPACK y anm0000.dat de START: 3399 planos EN, 833 únicos; 3416 planos JP, 849 únicos. Sin errores de decodificación ANM. Comparación por dimensiones, profundidad y SHA256 de índices desentrelazados: 49 planos únicos EN ausentes en JP. Criba por paletas de baja cromaticidad y presencia de píxeles claros: 166 candidatos EN. Inspección de hojas de contacto de los 166 candidatos y 49 diferentes (172 planos distintos en total). No equivale a inspección visual de los 833 planos ni de todas las variantes CLUT. TXPPACK EN: 221 recursos; JP: 220; 30 diferentes por RGBA/nombre, inspeccionados visualmente. Se extrae el plano TXP desde el final del miembro, con desentrelazado cuando corresponde; el encabezado EN puede incluir 960 bytes adicionales de paleta/relleno respecto al JP.

## Resultados
- ANMPACK índice 37, anm9001.lzs bloque 0 plano 0: atlas 256x96 4bpp ornamental solo de mayúsculas, no compatible directamente con prólogo. SHA256 índices 1366dfd5277042b9e8680d0ff55e7daa38898929d1a45ab155c9b15c702cddec.
- ANMPACK índice 153, anm7101.dat bloque 1 plano 0: 512x256 4bpp. SHA256 índices 5cde95e03fc8ce4a8a154a173320947c4e8a0fddcba7563f61c4a85328b4b2a1. Lectura visual del original: 23/26 minúsculas a–z (abcdefghiklmnoprstuvwxy); faltan j q z. Para las 11 líneas españolas históricas se necesitan q y z, no j. Vocales acentuadas requieren tratamiento aparte.
- ANMPACK índice 286, anm8310.dat bloque 2 planos 0 y 1: carta de Hanako, 512x256 4bpp cada plano. Minúsculas cursivas, incluida z en Rozy. SHA256 índices 05766e716e8af865bdcfeebcd5ab174ca9ca3de881e2d5e3ebbab2aa2d6cdefc y 8840779db1d81b78b9d8bbd9d8b3db1acd8d8f085670f8538417771a2e28e379. No es fuente idéntica al prólogo.
- ANMPACK índice 62, anm8407.dat bloque 6 plano 0: 512x128 4bpp, letra redondeada fina, diferente del prólogo. SHA256 índices cbfb98b6f43040e89a071b49c92f86adcdd9babb2cec0430b91e84a1ff30f61d.
- TXPPACK name.txp: 256x256, 4bpp, 33808 bytes EN. Plano de 32768 bytes al final, swizzle 1, primer banco de 16 colores. Nombres ingleses extraídos; tipografía distinta del prólogo. Donante para nombres, no traducción intermedia.
- FontB0000.txp EN: alfabeto completo, fuente de diálogo distinta; no usar automáticamente para el prólogo.

No se encontró un atlas complementario completo de minúsculas idéntico al prólogo entre los recursos revisados. No se afirma ausencia absoluta en recursos no inspeccionados visualmente, otras CLUT, MAPPACK o variantes START no cubiertas. Los PNG de referencia quedan locales. No hay nueva reinserción ni prueba PPSSPP. La siguiente fase debe conservar el banco de glifos exactos y evaluar donantes adicionales antes de sintetizar q, z o tildes.
