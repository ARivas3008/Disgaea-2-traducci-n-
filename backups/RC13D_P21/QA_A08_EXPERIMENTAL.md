# P21-A08 experimental — INC-001: grafo nativo de carteles

## Evidencia de esta sesión
ZIP JP disponible parcialmente (334102528 bytes); se descomprimió un prefijo de 783403223 bytes, no la ISO completa. START_JP.LZS original recuperado íntegramente (5012594 bytes, SHA-256 16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18). ANM 9001 original, bloque 68, SHA-256 9e15e7d942d64e4a0df066d07ab33a78050c98c8aaa23098313fb0015414175f. No hay acceso binario a P20/A07 en esta sesión; no se certifica hash de ISO completa.

## Cambio candidato
A02 mantiene una topología de 123 pistas y 1627 composiciones. A08 parte del ANM original, no de las pistas duplicadas. Atlas nativo de 256×96, 4 bpp, deswizzle PSP comprobado por roundtrip exacto. Se recortan exclusivamente columnas transparentes de glifos originales y se agrupan entre uno y tres glifos (un token puede incluir espacio). No se usa IA ni se crean glifos ajenos. Se conserva la CLUT y las dos franjas originales en su posición y con sus píxeles originales. Se conservan las cinco traducciones de P19/P20 completas: TU TURNO, TURNO ENEMIGO, FIN DE LA PARTIDA, INICIO DE FASE, FASE SUPERADA. Las tres variantes de FASE SUPERADA conservan sus pistas respectivas. Las tres pistas sobrantes de TU TURNO se mantienen con una tesela transparente. Se adaptan pivote y posición horizontal conservando los otros valores de transformación, claves, tiempos y banderas. El agrupamiento y el nuevo reparto de movimiento de los glifos son decisiones experimentales, no aprobación visual.

| Dato | JP | A02 | A08 bloque local |
|---|---:|---:|---:|
| Pistas | 109 | 123 | 109 |
| Grupos | 7 | 7 | 7 |
| Composiciones | 1377 | 1627 | 1377 |
| Transformaciones | 293 | 472 | 506 |
| Rectángulos | 18 | 21 | 22 |
| Bytes | 35324 | 41404 | 38796 |

SHA-256 A08 bloque: e29bfb7fef2f15347c48b7eaa3a03f1c5c6cc3014e7a5184c593d1bfe69ccca2. Grafo y grupos cotejados byte a byte con JP. Verificación de todos los campos de composición no gráficos; transformaciones y rectángulos no textuales conservados. Los otros 72 bloques ANM son idénticos. Recomposición local del START original con el compresor equivalente a V93-S02: descompresión exacta y 20 miembros no ANM idénticos. Tamaño 5015238 B, SHA b03cffb10cb13875823f8751e11b527a47eb2295cbe7b1282995545aec7ea665. **Excede por 1734 bytes la capacidad de START original (5013504)**; no se escribió a una ISO. A07 tiene un START históricamente más pequeño (4957072 B), pero el tamaño final sobre A07 debe medirse, no extrapolarse. El reinserter experimental exige JP/A07 exactas, bloque A02 exacto, límite de tamaño y verificación de todos los bytes externos a las dos escrituras. No se ejecutó todavía ese reinserter sobre A07. Los scripts remotos son copias de la lógica local; no se han reejecutado desde GitHub.

## Puertas restantes
- INC-001: ejecutar D01 como control y A08 como candidato, con batalla real y cinco eventos (incluyendo derrota y las tres variantes de victoria); confirmar legibilidad, movimiento, transición y ausencia de regresiones. No considerar demostrado que el número de pistas fuera la causa.
- INC-003: probar máximos válidos de cada campo en registros p1/p2, incluidas cifras de daño de 64 bits, con captura real; A04 solo modelo.
- INC-011: probar los ocho colores y el uso especial ID317 Borrar; conservar semántica hasta identificar consumidor y comprobarlo.
- INC-002,004–010: pruebas visuales de las modificaciones históricas A01–A07, incluyendo títulos largos, descripciones, sala de música, lanzamiento y menús; no tocar nombres largos de armas.
- DLC: trasladar únicamente correcciones compatibles después de validar los cinco grupos y las 18 variantes desde originales. No se han editado DLC en A08.
- No se distribuye ISO, ANM extraído o parcheador nuevo. 0/11 incidencias cerradas visualmente en esta sesión. A08 es alternativa aislada, no se incorpora automáticamente al recuperador A07 ni se marca aprobada.
